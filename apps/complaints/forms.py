from django import forms
from .models import Complaint, CorrectionRequest

class ComplaintForm(forms.ModelForm):
    class Meta:
        model = Complaint
        fields = ("parcel", "description")
        widgets = {"description": forms.Textarea(attrs={"rows": 5})}

class CorrectionForm(forms.ModelForm):
    FIELD_CHOICES = [
        ("recorded_holder", "Owner / Recorded Holder Name"),
        ("land_use", "Land Use (e.g., Cultivated, Barren)"),
        ("sub_survey_number", "Sub-Survey Number"),
        ("khasra_number", "Khasra Number"),
    ]
    field_to_correct = forms.ChoiceField(choices=FIELD_CHOICES)

    class Meta:
        model = CorrectionRequest
        fields = ("parcel", "field_to_correct", "existing_value",
                  "proposed_value", "supporting_document")