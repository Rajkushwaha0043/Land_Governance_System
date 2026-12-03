from django.contrib.gis import admin
from .models import LandParcel, Region

@admin.register(Region)
class RegionAdmin(admin.ModelAdmin):
    list_display = ("village", "tehsil", "district", "state")

@admin.register(LandParcel)
class LandParcelAdmin(admin.GISModelAdmin):
    list_display = ("parcel_id", "survey_number", "land_type", "verification_status")
    list_filter = ("land_type", "verification_status")
    search_fields = ("parcel_id", "survey_number", "recorded_holder")
