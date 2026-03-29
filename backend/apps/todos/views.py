from datetime import timedelta

from django.db.models import Case, IntegerField, Q, Value, When
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.todos.models import Todo
from apps.todos.serializers import TodoSerializer


class TodoListCreateView(generics.ListCreateAPIView):
    serializer_class = TodoSerializer

    def get_queryset(self):
        queryset = Todo.objects.filter(user=self.request.user).select_related("category")

        keyword = self.request.query_params.get("keyword")
        category = self.request.query_params.get("category")
        status_filter = self.request.query_params.get("status")
        priority = self.request.query_params.get("priority")
        ordering = self.request.query_params.get("ordering", "deadline")

        if keyword:
            queryset = queryset.filter(Q(title__icontains=keyword) | Q(description__icontains=keyword))

        if category:
            queryset = queryset.filter(category_id=category)

        if priority:
            queryset = queryset.filter(priority=priority)

        now = timezone.now()
        if status_filter == "completed":
            queryset = queryset.filter(status=Todo.Status.COMPLETED)
        elif status_filter == "pending":
            queryset = queryset.filter(status=Todo.Status.PENDING)
        elif status_filter == "overdue":
            queryset = queryset.filter(status=Todo.Status.PENDING, deadline__lt=now)
        elif status_filter == "upcoming":
            queryset = queryset.filter(
                status=Todo.Status.PENDING,
                deadline__gte=now,
                deadline__lte=now + timedelta(days=3),
            )

        priority_rank = Case(
            When(priority=Todo.Priority.HIGH, then=Value(0)),
            When(priority=Todo.Priority.MEDIUM, then=Value(1)),
            default=Value(2),
            output_field=IntegerField(),
        )
        queryset = queryset.annotate(priority_rank=priority_rank)

        ordering_map = {
            "deadline": ["deadline", "-create_time"],
            "-deadline": ["-deadline", "-create_time"],
            "create_time": ["create_time"],
            "-create_time": ["-create_time"],
            "priority": ["priority_rank", "deadline"],
            "-priority": ["-priority_rank", "deadline"],
        }
        return queryset.order_by(*ordering_map.get(ordering, ["deadline", "-create_time"]))


class TodoDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = TodoSerializer

    def get_queryset(self):
        return Todo.objects.filter(user=self.request.user).select_related("category")


@api_view(["PATCH"])
@permission_classes([IsAuthenticated])
def complete_todo(request, pk):
    todo = get_object_or_404(Todo, pk=pk, user=request.user)
    todo.status = Todo.Status.COMPLETED
    todo.finish_time = timezone.now()
    todo.save(update_fields=["status", "finish_time", "update_time"])
    return Response(TodoSerializer(todo, context={"request": request}).data)


@api_view(["PATCH"])
@permission_classes([IsAuthenticated])
def restore_todo(request, pk):
    todo = get_object_or_404(Todo, pk=pk, user=request.user)
    todo.status = Todo.Status.PENDING
    todo.finish_time = None
    todo.save(update_fields=["status", "finish_time", "update_time"])
    return Response(TodoSerializer(todo, context={"request": request}).data, status=status.HTTP_200_OK)
