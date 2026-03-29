from django.utils import timezone
from rest_framework import serializers

from apps.todos.models import Todo


class TodoSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    is_overdue = serializers.SerializerMethodField()
    status_label = serializers.SerializerMethodField()

    class Meta:
        model = Todo
        fields = (
            "id",
            "category",
            "category_name",
            "title",
            "description",
            "priority",
            "status",
            "status_label",
            "deadline",
            "create_time",
            "update_time",
            "finish_time",
            "remark",
            "is_overdue",
        )

    def get_is_overdue(self, obj):
        return obj.is_overdue

    def get_status_label(self, obj):
        if obj.status == Todo.Status.COMPLETED:
            return "已完成"
        if obj.deadline and obj.deadline < timezone.now():
            return "已逾期"
        return "未完成"

    def validate_category(self, value):
        request = self.context["request"]
        if value and value.user_id != request.user.id:
            raise serializers.ValidationError("不能使用其他用户的分类。")
        return value

    def validate_title(self, value):
        if not value.strip():
            raise serializers.ValidationError("标题不能为空。")
        return value.strip()

    def create(self, validated_data):
        return Todo.objects.create(user=self.context["request"].user, **validated_data)
