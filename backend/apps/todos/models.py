from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone

from apps.categories.models import Category


class Todo(models.Model):
    class Priority(models.TextChoices):
        HIGH = "high", "高"
        MEDIUM = "medium", "中"
        LOW = "low", "低"

    class Status(models.TextChoices):
        PENDING = "pending", "未完成"
        COMPLETED = "completed", "已完成"

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="todos")
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        related_name="todos",
        null=True,
        blank=True,
    )
    title = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    priority = models.CharField(
        max_length=10, choices=Priority.choices, default=Priority.MEDIUM
    )
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.PENDING
    )
    deadline = models.DateTimeField(null=True, blank=True)
    create_time = models.DateTimeField(auto_now_add=True)
    update_time = models.DateTimeField(auto_now=True)
    finish_time = models.DateTimeField(null=True, blank=True)
    remark = models.TextField(blank=True)

    class Meta:
        ordering = ["status", "deadline", "-create_time"]

    @property
    def is_overdue(self):
        return (
            self.status != self.Status.COMPLETED
            and self.deadline is not None
            and self.deadline < timezone.now()
        )

    def __str__(self):
        return self.title

# Create your models here.
