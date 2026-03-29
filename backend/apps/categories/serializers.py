from rest_framework import serializers

from apps.categories.models import Category


class CategorySerializer(serializers.ModelSerializer):
    task_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Category
        fields = ("id", "name", "task_count", "create_time", "update_time")

    def validate_name(self, value):
        user = self.context["request"].user
        query = Category.objects.filter(user=user, name=value)
        if self.instance:
            query = query.exclude(pk=self.instance.pk)
        if query.exists():
            raise serializers.ValidationError("分类名称已存在。")
        return value
