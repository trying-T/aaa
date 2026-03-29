from django.urls import path

from apps.statistics_api.views import StatisticsOverviewView


urlpatterns = [
    path("overview/", StatisticsOverviewView.as_view()),
]
