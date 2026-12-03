from rest_framework import serializers
from apps.complaints.models import Complaint, CorrectionRequest

class ComplaintSerializer(serializers.ModelSerializer):
    class Meta:
        model = Complaint
        fields = ("id", "complaint_number", "parcel", "description",
                  "status", "officer_remarks", "assigned_officer",
                  "created_at", "updated_at")
        read_only_fields = ("id", "complaint_number", "created_at", "updated_at")

class CorrectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = CorrectionRequest
        fields = ("id", "parcel", "field_to_correct", "existing_value",
                  "proposed_value", "supporting_document", "status",
                  "reviewed_by", "review_remarks", "created_at")
        read_only_fields = ("id", "status", "reviewed_by", "review_remarks", "created_at")
