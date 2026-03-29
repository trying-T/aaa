from django.contrib import admin

from apps.todos.models import Todo


@admin.register(Todo)
class TodoAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "user", "priority", "status", "deadline", "finish_time")
    list_filter = ("priority", "status")
    search_fields = ("title", "description", "remark", "user__username")

# Register your models here.
