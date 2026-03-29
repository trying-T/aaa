from datetime import timedelta

from django.db.models import Count, Q
from django.db.models.functions import TruncDate
from django.utils import timezone
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.todos.models import Todo


class StatisticsOverviewView(APIView):
    def get(self, request):
        queryset = Todo.objects.filter(user=request.user).select_related("category")
        now = timezone.now()
        total_count = queryset.count()
        completed_count = queryset.filter(status=Todo.Status.COMPLETED).count()
        pending_count = queryset.filter(status=Todo.Status.PENDING).count()
        overdue_count = queryset.filter(status=Todo.Status.PENDING, deadline__lt=now).count()
        upcoming_count = queryset.filter(
            status=Todo.Status.PENDING,
            deadline__gte=now,
            deadline__lte=now + timedelta(days=3),
        ).count()
        completion_rate = round((completed_count / total_count) * 100, 1) if total_count else 0

        category_breakdown = list(
            queryset.values("category__name")
            .annotate(count=Count("id"))
            .order_by("-count", "category__name")
        )
        category_breakdown = [
            {"name": item["category__name"] or "未分类", "count": item["count"]}
            for item in category_breakdown
        ]

        trend_start = (now - timedelta(days=6)).date()
        completed_trend = (
            queryset.filter(status=Todo.Status.COMPLETED, finish_time__date__gte=trend_start)
            .annotate(day=TruncDate("finish_time"))
            .values("day")
            .annotate(count=Count("id"))
            .order_by("day")
        )
        trend_map = {item["day"]: item["count"] for item in completed_trend}
        completion_trend = []
        for index in range(7):
            day = trend_start + timedelta(days=index)
            completion_trend.append({"date": day.isoformat(), "count": trend_map.get(day, 0)})

        focus_items = list(
            queryset.filter(status=Todo.Status.PENDING)
            .filter(Q(deadline__isnull=False))
            .order_by("deadline")[:5]
            .values("id", "title", "deadline", "priority")
        )

        return Response(
            {
                "total_count": total_count,
                "completed_count": completed_count,
                "pending_count": pending_count,
                "overdue_count": overdue_count,
                "upcoming_count": upcoming_count,
                "completion_rate": completion_rate,
                "category_breakdown": category_breakdown,
                "completion_trend": completion_trend,
                "focus_items": focus_items,
            }
        )
