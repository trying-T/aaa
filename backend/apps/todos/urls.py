from django.urls import path

from apps.todos.views import TodoDetailView, TodoListCreateView, complete_todo, restore_todo


urlpatterns = [
    path("", TodoListCreateView.as_view()),
    path("<int:pk>/", TodoDetailView.as_view()),
    path("<int:pk>/complete/", complete_todo),
    path("<int:pk>/restore/", restore_todo),
]
