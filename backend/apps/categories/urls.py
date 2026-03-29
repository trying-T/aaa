from django.urls import path

from apps.categories.views import CategoryDetailView, CategoryListCreateView


urlpatterns = [
    path("", CategoryListCreateView.as_view()),
    path("<int:pk>/", CategoryDetailView.as_view()),
]
