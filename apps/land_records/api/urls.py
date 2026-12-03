from django.urls import include, path
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r"parcels", views.ParcelViewSet, basename="parcel")

urlpatterns = [path("", include(router.urls))]
