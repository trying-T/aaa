from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from apps.assistant.services import TodoAssistantService
from apps.categories.models import Category
from apps.todos.models import Todo


class FakeSiliconFlowClient:
    def __init__(self, responses):
        self.responses = responses
        self.calls = []
        self.model = "fake-model"

    def create_chat_completion(self, *, messages, tools=None):
        self.calls.append({"messages": messages, "tools": tools})
        return self.responses.pop(0)


class TodoAssistantServiceTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="alice", password="secret123")
        self.category = Category.objects.create(user=self.user, name="Work")
        self.todo = Todo.objects.create(
            user=self.user,
            category=self.category,
            title="Prepare weekly summary",
            priority=Todo.Priority.HIGH,
        )

    def test_summary_response_without_actions(self):
        client = FakeSiliconFlowClient(
            [
                {
                    "model": "fake-model",
                    "choices": [{"message": {"content": "你当前有 1 条高优先级待办。"}}],
                    "usage": {"total_tokens": 12},
                }
            ]
        )

        service = TodoAssistantService(user=self.user, client=client)
        result = service.respond(
            message="帮我总结一下我的待办",
            history=[],
            allow_actions=False,
        )

        self.assertEqual(result["reply"], "你当前有 1 条高优先级待办。")
        self.assertFalse(result["executed_actions"])
        self.assertIsNone(client.calls[0]["tools"])

    def test_tool_call_can_complete_todo(self):
        client = FakeSiliconFlowClient(
            [
                {
                    "model": "fake-model",
                    "choices": [
                        {
                            "message": {
                                "content": "",
                                "tool_calls": [
                                    {
                                        "id": "call_1",
                                        "type": "function",
                                        "function": {
                                            "name": "complete_todo",
                                            "arguments": '{"todo_id": %d}' % self.todo.id,
                                        },
                                    }
                                ],
                            }
                        }
                    ],
                },
                {
                    "model": "fake-model",
                    "choices": [{"message": {"content": "已经帮你完成这条待办。"}}],
                    "usage": {"total_tokens": 24},
                },
            ]
        )

        service = TodoAssistantService(user=self.user, client=client)
        result = service.respond(
            message="把周报任务标记为完成",
            history=[],
            allow_actions=True,
        )

        self.todo.refresh_from_db()
        self.assertEqual(self.todo.status, Todo.Status.COMPLETED)
        self.assertEqual(result["reply"], "已经帮你完成这条待办。")
        self.assertEqual(result["executed_actions"][0]["name"], "complete_todo")


class AssistantChatViewTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username="bob", password="secret123")
        self.client.force_authenticate(self.user)

    @override_settings(SILICONFLOW_API_KEY="")
    def test_returns_503_when_api_key_missing(self):
        response = self.client.post(
            "/api/assistant/chat/",
            {"message": "帮我总结一下", "history": [], "allow_actions": False},
            format="json",
        )

        self.assertEqual(response.status_code, 503)
        self.assertIn("SILICONFLOW_API_KEY", response.data["detail"])

    @patch("apps.assistant.views.build_assistant_service")
    def test_chat_endpoint_returns_assistant_payload(self, build_service):
        build_service.return_value.respond.return_value = {
            "reply": "这是你的待办总结。",
            "executed_actions": [],
            "model": "fake-model",
            "usage": {"total_tokens": 15},
        }

        response = self.client.post(
            "/api/assistant/chat/",
            {"message": "帮我总结一下", "history": [], "allow_actions": False},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["reply"], "这是你的待办总结。")
