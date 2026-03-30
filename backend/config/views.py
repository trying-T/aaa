from pathlib import Path

from django.http import Http404
from django.shortcuts import render


def spa_entry(request):
    template_path = Path(__file__).resolve().parent.parent / "webapp" / "templates" / "index.html"
    if not template_path.exists():
        raise Http404("前端构建产物不存在，请先执行打包脚本。")
    return render(request, "index.html")
