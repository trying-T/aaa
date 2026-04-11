from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import timedelta
from types import SimpleNamespace
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from django.conf import settings
from django.db.models import Q
from django.utils import timezone
from rest_framework.exceptions import ValidationError as DRFValidationError

from apps.categories.models import Category
from apps.categories.serializers import CategorySerializer
from apps.todos.models import Todo
from apps.todos.serializers import TodoSerializer


class AssistantConfigurationError(Exception):
    pass


class AssistantServiceError(Exception):
    pass


class ToolExecutionError(Exception):
    pass


@dataclass
class ToolActionRecord:
    name: str
    arguments: dict
    result: dict


class SiliconFlowClient:
    def __init__(self, api_key, base_url, model, timeout):
        if not api_key:
            raise AssistantConfigurationError(
                "SILICONFLOW_API_KEY is missing. Add it to backend/.env before using the AI assistant."
            )

        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout

    def create_chat_completion(self, *, messages, tools=None):
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "temperature": 0.2,
            "max_tokens": 1200,
        }
        if tools:
            payload["tools"] = tools

        request = Request(
            url=f"{self.base_url}/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )

        try:
            with urlopen(request, timeout=self.timeout) as response:
                return json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="ignore")
            raise AssistantServiceError(
                f"SiliconFlow request failed with HTTP {exc.code}: {detail or exc.reason}"
            ) from exc
        except URLError as exc:
            raise AssistantServiceError(f"Unable to reach SiliconFlow: {exc.reason}") from exc
        except json.JSONDecodeError as exc:
            raise AssistantServiceError("SiliconFlow returned invalid JSON.") from exc


class TodoAssistantToolbox:
    def __init__(self, user):
        self.user = user

    def get_tool_definitions(self):
        return [
            {
                "type": "function",
                "function": {
                    "name": "list_todos",
                    "description": "Read the user's todos before answering questions or deciding which task to operate on.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "status": {
                                "type": "string",
                                "enum": ["pending", "completed", "overdue", "upcoming"],
                            },
                            "priority": {
                                "type": "string",
                                "enum": ["high", "medium", "low"],
                            },
                            "category_name": {"type": "string"},
                            "keyword": {"type": "string"},
                            "limit": {
                                "type": "integer",
                                "minimum": 1,
                                "maximum": 20,
                                "default": 10,
                            },
                        },
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "list_categories",
                    "description": "Read the user's category list and related task counts.",
                    "parameters": {"type": "object", "properties": {}},
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "create_category",
                    "description": "Create a new category when the user explicitly asks for one and it does not already exist.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "name": {"type": "string", "description": "Category name."}
                        },
                        "required": ["name"],
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "create_todo",
                    "description": "Create a new todo for the user.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "title": {"type": "string"},
                            "description": {"type": "string"},
                            "category_name": {
                                "type": "string",
                                "description": "Use an existing category name.",
                            },
                            "priority": {
                                "type": "string",
                                "enum": ["high", "medium", "low"],
                            },
                            "deadline": {
                                "type": "string",
                                "description": "ISO 8601 datetime, for example 2026-04-12T09:00:00+08:00.",
                            },
                            "remark": {"type": "string"},
                        },
                        "required": ["title"],
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "update_todo",
                    "description": "Update an existing todo. Use todo_id from the current snapshot or list_todos results.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "todo_id": {"type": "integer"},
                            "title": {"type": "string"},
                            "description": {"type": "string"},
                            "category_name": {
                                "type": ["string", "null"],
                                "description": "Set to null to clear the category.",
                            },
                            "priority": {
                                "type": "string",
                                "enum": ["high", "medium", "low"],
                            },
                            "deadline": {
                                "type": ["string", "null"],
                                "description": "ISO 8601 datetime. Set to null to clear it.",
                            },
                            "remark": {"type": "string"},
                        },
                        "required": ["todo_id"],
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "complete_todo",
                    "description": "Mark a todo as completed.",
                    "parameters": {
                        "type": "object",
                        "properties": {"todo_id": {"type": "integer"}},
                        "required": ["todo_id"],
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "restore_todo",
                    "description": "Restore a completed todo back to pending.",
                    "parameters": {
                        "type": "object",
                        "properties": {"todo_id": {"type": "integer"}},
                        "required": ["todo_id"],
                    },
                },
            },
        ]

    def execute_tool(self, name, arguments):
        method = getattr(self, name, None)
        if method is None:
            return {"ok": False, "error": f"Unsupported tool: {name}"}

        try:
            result = method(**arguments)
            return {"ok": True, "data": result}
        except (ToolExecutionError, DRFValidationError, ValueError) as exc:
            return {"ok": False, "error": str(exc)}

    def list_todos(self, status=None, priority=None, category_name=None, keyword=None, limit=10):
        queryset = Todo.objects.filter(user=self.user).select_related("category")

        if priority:
            queryset = queryset.filter(priority=priority)
        if category_name:
            queryset = queryset.filter(category__name__iexact=category_name)
        if keyword:
            queryset = queryset.filter(
                Q(title__icontains=keyword)
                | Q(description__icontains=keyword)
                | Q(remark__icontains=keyword)
            )

        now = timezone.now()
        if status == "completed":
            queryset = queryset.filter(status=Todo.Status.COMPLETED)
        elif status == "pending":
            queryset = queryset.filter(status=Todo.Status.PENDING)
        elif status == "overdue":
            queryset = queryset.filter(status=Todo.Status.PENDING, deadline__lt=now)
        elif status == "upcoming":
            queryset = queryset.filter(
                status=Todo.Status.PENDING,
                deadline__gte=now,
                deadline__lte=now + timedelta(days=3),
            )

        limit = max(1, min(limit or 10, 20))
        todos = [
            self._compact_todo(todo)
            for todo in queryset.order_by("status", "deadline", "-create_time")[:limit]
        ]
        return {"count": len(todos), "items": todos}

    def list_categories(self):
        items = [
            {
                "id": category.id,
                "name": category.name,
                "task_count": category.todos.count(),
            }
            for category in Category.objects.filter(user=self.user).order_by("name")
        ]
        return {"count": len(items), "items": items}

    def create_category(self, name):
        cleaned_name = name.strip()
        if not cleaned_name:
            raise ToolExecutionError("Category name cannot be empty.")

        existing = Category.objects.filter(user=self.user, name__iexact=cleaned_name).first()
        if existing:
            return {
                "message": "Category already exists.",
                "category": CategorySerializer(existing, context=self._context()).data,
            }

        serializer = CategorySerializer(
            data={"name": cleaned_name},
            context=self._context(),
        )
        serializer.is_valid(raise_exception=True)
        category = serializer.save(user=self.user)
        return {
            "message": "Category created.",
            "category": CategorySerializer(category, context=self._context()).data,
        }

    def create_todo(
        self,
        title,
        description="",
        category_name=None,
        priority=Todo.Priority.MEDIUM,
        deadline=None,
        remark="",
    ):
        payload = {
            "title": title,
            "description": description,
            "priority": priority or Todo.Priority.MEDIUM,
            "deadline": deadline,
            "remark": remark,
        }
        if category_name:
            payload["category"] = self._resolve_category(category_name).id

        serializer = TodoSerializer(data=payload, context=self._context())
        serializer.is_valid(raise_exception=True)
        todo = serializer.save()
        return {
            "message": "Todo created.",
            "todo": TodoSerializer(todo, context=self._context()).data,
        }

    def update_todo(
        self,
        todo_id,
        title=None,
        description=None,
        category_name_marker=False,
        category_name=None,
        deadline_marker=False,
        deadline=None,
        priority=None,
        remark=None,
    ):
        todo = self._get_todo(todo_id)
        payload = {}

        if title is not None:
            payload["title"] = title
        if description is not None:
            payload["description"] = description
        if priority is not None:
            payload["priority"] = priority
        if remark is not None:
            payload["remark"] = remark

        if category_name_marker:
            if category_name is None:
                payload["category"] = None
            else:
                payload["category"] = self._resolve_category(category_name).id

        if deadline_marker:
            payload["deadline"] = deadline

        serializer = TodoSerializer(todo, data=payload, partial=True, context=self._context())
        serializer.is_valid(raise_exception=True)
        updated_todo = serializer.save()
        return {
            "message": "Todo updated.",
            "todo": TodoSerializer(updated_todo, context=self._context()).data,
        }

    def complete_todo(self, todo_id):
        todo = self._get_todo(todo_id)
        todo.status = Todo.Status.COMPLETED
        todo.finish_time = timezone.now()
        todo.save(update_fields=["status", "finish_time", "update_time"])
        return {
            "message": "Todo marked as completed.",
            "todo": TodoSerializer(todo, context=self._context()).data,
        }

    def restore_todo(self, todo_id):
        todo = self._get_todo(todo_id)
        todo.status = Todo.Status.PENDING
        todo.finish_time = None
        todo.save(update_fields=["status", "finish_time", "update_time"])
        return {
            "message": "Todo restored to pending.",
            "todo": TodoSerializer(todo, context=self._context()).data,
        }

    def _get_todo(self, todo_id):
        todo = (
            Todo.objects.filter(user=self.user)
            .select_related("category")
            .filter(pk=todo_id)
            .first()
        )
        if todo is None:
            raise ToolExecutionError(f"Todo #{todo_id} does not exist for the current user.")
        return todo

    def _resolve_category(self, category_name):
        category = Category.objects.filter(user=self.user, name__iexact=category_name.strip()).first()
        if category is None:
            raise ToolExecutionError(
                f'Category "{category_name}" does not exist. Create it first or choose an existing category.'
            )
        return category

    def _context(self):
        return {"request": SimpleNamespace(user=self.user)}

    def _compact_todo(self, todo):
        return {
            "id": todo.id,
            "title": todo.title,
            "status": todo.status,
            "priority": todo.priority,
            "category_name": todo.category.name if todo.category else "",
            "deadline": todo.deadline.isoformat() if todo.deadline else None,
            "is_overdue": todo.is_overdue,
        }


class TodoAssistantService:
    def __init__(self, user, client):
        self.user = user
        self.client = client
        self.toolbox = TodoAssistantToolbox(user)

    def respond(self, *, message, history, allow_actions):
        messages = self._build_messages(message=message, history=history, allow_actions=allow_actions)
        tools = self.toolbox.get_tool_definitions() if allow_actions else None
        executed_actions = []

        for _ in range(3):
            completion = self.client.create_chat_completion(messages=messages, tools=tools)
            choice = completion.get("choices", [{}])[0]
            assistant_message = choice.get("message") or {}
            tool_calls = assistant_message.get("tool_calls") or []

            if tool_calls and allow_actions:
                messages.append(
                    {
                        "role": "assistant",
                        "content": assistant_message.get("content") or "",
                        "tool_calls": tool_calls,
                    }
                )

                for tool_call in tool_calls:
                    tool_name = tool_call["function"]["name"]
                    arguments = self._parse_tool_arguments(tool_call["function"].get("arguments"))
                    normalized_arguments = self._normalize_tool_arguments(tool_name, arguments)
                    result = self.toolbox.execute_tool(tool_name, normalized_arguments)
                    executed_actions.append(
                        ToolActionRecord(
                            name=tool_name,
                            arguments=normalized_arguments,
                            result=result,
                        )
                    )
                    messages.append(
                        {
                            "role": "tool",
                            "tool_call_id": tool_call["id"],
                            "content": json.dumps(result, ensure_ascii=False),
                        }
                    )
                continue

            reply = (assistant_message.get("content") or "").strip()
            if not reply:
                reply = "I finished the analysis, but the model did not return a textual reply."

            return {
                "reply": reply,
                "executed_actions": [
                    {
                        "name": action.name,
                        "arguments": action.arguments,
                        "result": action.result,
                    }
                    for action in executed_actions
                ],
                "model": completion.get("model", self.client.model),
                "usage": completion.get("usage", {}),
            }

        raise AssistantServiceError("The assistant did not finish after multiple tool-calling rounds.")

    def _build_messages(self, *, message, history, allow_actions):
        snapshot = build_snapshot(self.user)
        system_prompt = self._build_system_prompt(snapshot=snapshot, allow_actions=allow_actions)
        messages = [{"role": "system", "content": system_prompt}]

        for item in history[-2:]:
            messages.append({"role": item["role"], "content": item["content"].strip()[:4000]})

        messages.append({"role": "user", "content": message})
        return messages

    def _build_system_prompt(self, *, snapshot, allow_actions):
        action_policy = (
            "You may call tools to create categories, create todos, update todos, complete todos, and restore todos when the user clearly asks for it."
            if allow_actions
            else "Do not claim that you changed data. You can only answer questions and summarize the current todos."
        )

        return (
            "You are an AI copilot for a personal todo system.\n"
            "Always answer in Chinese.\n"
            "Stay grounded in the provided snapshot and tool results. If information is missing, say so.\n"
            "Prefer concise, actionable answers with risk reminders and next-step suggestions when useful.\n"
            "Never invent todo IDs, category names, or deadlines.\n"
            "If the user's instruction is ambiguous and an action would be risky, ask a follow-up question instead of guessing.\n"
            f"{action_policy}\n"
            "Current todo snapshot at request start:\n"
            f"{json.dumps(snapshot, ensure_ascii=False, indent=2)}"
        )

    def _parse_tool_arguments(self, raw_arguments):
        if not raw_arguments:
            return {}

        try:
            return json.loads(raw_arguments)
        except json.JSONDecodeError as exc:
            raise AssistantServiceError("The model returned invalid tool arguments.") from exc

    def _normalize_tool_arguments(self, tool_name, arguments):
        normalized = dict(arguments)
        if tool_name == "update_todo":
            normalized["category_name_marker"] = "category_name" in arguments
            normalized["deadline_marker"] = "deadline" in arguments
        return normalized


def build_snapshot(user):
    now = timezone.localtime()
    queryset = Todo.objects.filter(user=user).select_related("category")
    total_count = queryset.count()
    completed_count = queryset.filter(status=Todo.Status.COMPLETED).count()
    overdue_count = queryset.filter(status=Todo.Status.PENDING, deadline__lt=now).count()
    upcoming_count = queryset.filter(
        status=Todo.Status.PENDING,
        deadline__gte=now,
        deadline__lte=now + timedelta(days=3),
    ).count()

    todos = []
    for todo in queryset.order_by("status", "deadline", "-create_time")[:40]:
        todos.append(
            {
                "id": todo.id,
                "title": todo.title,
                "status": todo.status,
                "priority": todo.priority,
                "category_name": todo.category.name if todo.category else "",
                "deadline": todo.deadline.isoformat() if todo.deadline else None,
                "description": _clip_text(todo.description),
                "remark": _clip_text(todo.remark),
                "is_overdue": todo.is_overdue,
            }
        )

    categories = [
        {
            "id": category.id,
            "name": category.name,
            "task_count": category.todos.count(),
        }
        for category in Category.objects.filter(user=user).order_by("name")
    ]

    return {
        "generated_at": now.isoformat(),
        "overview": {
            "total_count": total_count,
            "completed_count": completed_count,
            "pending_count": total_count - completed_count,
            "overdue_count": overdue_count,
            "upcoming_count": upcoming_count,
        },
        "categories": categories,
        "todos": todos,
    }


def build_assistant_service(user):
    client = SiliconFlowClient(
        api_key=settings.SILICONFLOW_API_KEY,
        base_url=settings.SILICONFLOW_BASE_URL,
        model=settings.SILICONFLOW_MODEL,
        timeout=settings.SILICONFLOW_TIMEOUT,
    )
    return TodoAssistantService(user=user, client=client)


def _clip_text(value, limit=160):
    if not value:
        return ""
    cleaned = " ".join(value.split())
    if len(cleaned) <= limit:
        return cleaned
    return f"{cleaned[: limit - 3]}..."
