from rest_framework import serializers
from rest_framework_gis.serializers import GeoFeatureModelSerializer
from apps.land_records.models import LandParcel, Region

class RegionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Region
        fields = "__all__"

class ParcelGeoSerializer(GeoFeatureModelSerializer):
    village = serializers.CharField(source="region.village", read_only=True)
    tehsil = serializers.CharField(source="region.tehsil", read_only=True)
    district = serializers.CharField(source="region.district", read_only=True)
    class Meta:
        model = LandParcel
        geo_field = "boundary"
        id_field = "id"
        fields = ("id", "parcel_id", "survey_number", "land_type", "land_use",
                  "area_hectares", "recorded_holder", "verification_status",
                  "village", "tehsil", "district")
