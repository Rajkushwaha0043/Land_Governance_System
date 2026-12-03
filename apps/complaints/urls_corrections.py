from django.urls import path
from . import views
urlpatterns = [
    path("", views.correction_list, name="correction_list"),
    path("new/", views.correction_create, name="correction_create"),
    path("<int:pk>/", views.correction_detail, name="correction_detail"),
]