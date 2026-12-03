from django.urls import path
from . import views
urlpatterns = [path("<int:pk>/", views.parcel_detail, name="parcel_detail")]
