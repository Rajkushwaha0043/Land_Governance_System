from django.conf import settings
from django.db import models
from apps.land_records.models import LandParcel

def _gen_number(prefix):
    import uuid
    return f"{prefix}-{uuid.uuid4().hex[:8].upper()}"

class Complaint(models.Model):
    STATUS_CHOICES = [
        ("SUBMITTED", "Submitted"),
        ("UNDER_REVIEW", "Under Review"),
        ("ASSIGNED", "Assigned"),
        ("IN_PROGRESS", "In Progress"),
        ("RESOLVED", "Resolved"),
        ("REJECTED", "Rejected"),
    ]
    complaint_number = models.CharField(max_length=20, unique=True, blank=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="complaints")
    parcel = models.ForeignKey(LandParcel, on_delete=models.PROTECT, related_name="complaints")
    assigned_officer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="assigned_complaints")
    description = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="SUBMITTED")
    officer_remarks = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kw):
        if not self.complaint_number:
            self.complaint_number = _gen_number("CMP")
        super().save(*args, **kw)

class CorrectionRequest(models.Model):
    STATUS_CHOICES = [
        ("SUBMITTED", "Submitted"),
        ("APPROVED", "Approved"),
        ("REJECTED", "Rejected"),
        ("APPLIED", "Applied"),
    ]
    parcel = models.ForeignKey(LandParcel, on_delete=models.PROTECT, related_name="corrections")
    requested_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    field_to_correct = models.CharField(max_length=100)
    existing_value = models.TextField(blank=True)
    proposed_value = models.TextField()
    supporting_document = models.FileField(upload_to="corrections/%Y/%m/", blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="SUBMITTED")
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="reviewed_corrections")
    review_remarks = models.TextField(blank=True)
    admin_remarks = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
