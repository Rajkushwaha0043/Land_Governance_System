from django.conf import settings
from django.db import models
from apps.land_records.models import LandParcel

class LandDocument(models.Model):
    DOC_TYPE_CHOICES = [
        ("SALE_DEED", "Sale Deed"),
        ("MUTATION", "Mutation"),
        ("SURVEY_MAP", "Survey Map"),
        ("OTHER", "Other"),
    ]
    VERIFY_CHOICES = [("VERIFIED", "Verified"), ("UNVERIFIED", "Unverified")]
    parcel = models.ForeignKey(LandParcel, on_delete=models.CASCADE, related_name="documents")
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    document_type = models.CharField(max_length=30, choices=DOC_TYPE_CHOICES, default="OTHER")
    file = models.FileField(upload_to="land_documents/%Y/%m/")
    verification_status = models.CharField(max_length=20, choices=VERIFY_CHOICES, default="UNVERIFIED")
    uploaded_at = models.DateTimeField(auto_now_add=True)
