from django.urls import path
from . import views
urlpatterns = [
    path("statistics/", views.statistics, name="dash_statistics"),
    path("land-distribution/", views.land_distribution, name="dash_land"),
    path("complaint-statistics/", views.complaint_statistics, name="dash_complaints"),
]
