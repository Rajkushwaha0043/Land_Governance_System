from django.urls import path
from apps.land_records import views as land_views
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("services/", views.services, name="services"),
    path("search/", land_views.search, name="search"),
    path("api/announcements/", views.announcements_api, name="announcements_api"),
]
