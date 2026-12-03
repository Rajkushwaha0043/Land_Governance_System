from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("apps.core.urls")),
    path("accounts/", include("apps.accounts.urls")),
    path("map/", include("apps.gis_maps.urls")),
    path("parcels/", include("apps.land_records.urls")),
    path("complaints/", include("apps.complaints.urls")),
    path("corrections/", include("apps.complaints.urls_corrections")),
    path("documents/", include("apps.documents.urls")),
    path("dashboard/", include("apps.dashboard.urls")),
    path("api/auth/", include("apps.accounts.api.urls")),
    path("api/", include("apps.land_records.api.urls")),
    path("api/gis/", include("apps.gis_maps.api.urls")),
    path("api/complaints/", include("apps.complaints.api.urls")),
    path("api/corrections/", include("apps.complaints.api.urls_corrections")),
    path("api/dashboard/", include("apps.dashboard.api.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
