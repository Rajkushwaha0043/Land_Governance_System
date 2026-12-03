from django.urls import path
from . import views
urlpatterns = [
    path("", views.document_list, name="document_list"),
    path("upload/", views.upload, name="document_upload"),
]
