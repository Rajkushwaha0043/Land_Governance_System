"""Re-export land parcel GeoJSON endpoints under /api/gis/."""
from apps.land_records.api.views import ParcelViewSet
from django.urls import include, path
from rest_framework.routers import DefaultRouter

router = DefaultRouter()
router.register(r"parcels", ParcelViewSet, basename="parcel_gis")

urlpatterns = [path("", include(router.urls))]
