from django.db.models import Count
from rest_framework import generics
from rest_framework.exceptions import ValidationError

from apps.categories.models import Category
from apps.categories.serializers import CategorySerializer


class CategoryListCreateView(generics.ListCreateAPIView):
    serializer_class = CategorySerializer

    def get_queryset(self):
        return (
            Category.objects.filter(user=self.request.user)
            .annotate(task_count=Count("todos"))
            .order_by("name")
        )

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class CategoryDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = CategorySerializer

    def get_queryset(self):
        return Category.objects.filter(user=self.request.user).annotate(task_count=Count("todos"))

    def perform_destroy(self, instance):
        if instance.todos.exists():
            raise ValidationError({"detail": "该分类下仍有关联任务，无法删除。"})
        instance.delete()
