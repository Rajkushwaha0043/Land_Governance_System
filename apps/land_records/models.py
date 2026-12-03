from django.contrib.gis.db import models as gis_models
from django.db import models

class Region(models.Model):
    state = models.CharField(max_length=100)
    district = models.CharField(max_length=100)
    tehsil = models.CharField(max_length=100, blank=True)
    village = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=10, blank=True)
    class Meta:
        unique_together = [("state", "district", "tehsil", "village")]
        ordering = ["state", "district", "village"]
    def __str__(self):
        return f"{self.village}, {self.tehsil}, {self.district}, {self.state}"

class LandParcel(models.Model):
    LAND_TYPE_CHOICES = [
        ("AGRICULTURAL", "Agricultural"),
        ("RESIDENTIAL", "Residential"),
        ("COMMERCIAL", "Commercial"),
        ("OTHER", "Other"),
    ]
    VERIFICATION_CHOICES = [
        ("VERIFIED", "Verified"),
        ("UNVERIFIED", "Unverified"),
        ("DEMO", "Demo/Sample"),
    ]
    parcel_id = models.CharField(max_length=50, unique=True)
    survey_number = models.CharField(max_length=50, db_index=True)
    sub_survey_number = models.CharField(max_length=50, blank=True)
    khasra_number = models.CharField(max_length=50, blank=True)
    recorded_holder = models.CharField(max_length=200, blank=True)
    region = models.ForeignKey(Region, on_delete=models.PROTECT, related_name="parcels")
    area_hectares = models.DecimalField(max_digits=12, decimal_places=4, null=True, blank=True)
    land_type = models.CharField(max_length=20, choices=LAND_TYPE_CHOICES, default="AGRICULTURAL")
    land_use = models.CharField(max_length=100, blank=True)
    boundary = gis_models.MultiPolygonField(srid=4326, null=True, blank=True)
    verification_status = models.CharField(max_length=20, choices=VERIFICATION_CHOICES, default="DEMO")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        ordering = ["parcel_id"]
        indexes = [
            models.Index(fields=["survey_number"]),
            models.Index(fields=["land_type"]),
        ]
    def __str__(self):
        return f"{self.parcel_id} ({self.survey_number})"
