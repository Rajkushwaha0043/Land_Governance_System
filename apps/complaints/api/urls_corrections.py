from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import CorrectionViewSet
router = DefaultRouter()
router.register("", CorrectionViewSet, basename="correction")
urlpatterns = [path("", include(router.urls))]
