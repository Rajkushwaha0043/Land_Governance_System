from django.http import JsonResponse
from django.shortcuts import render
from .models import Announcement

def home(request):
    return render(request, "home.html")

def services(request):
    return render(request, "services.html")

def announcements_api(request):
    rows = list(Announcement.objects.filter(is_published=True).values(
        "id", "title", "body", "created_at"))
    for r in rows:
        r["created_at"] = r["created_at"].isoformat()
    return JsonResponse(rows, safe=False)
