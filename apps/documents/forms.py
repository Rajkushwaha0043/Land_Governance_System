from django import forms
from .models import LandDocument
from .validators import validate_upload

class LandDocumentForm(forms.ModelForm):
    class Meta:
        model = LandDocument
        fields = ("parcel", "document_type", "file")
    def clean_file(self):
        f = self.cleaned_data["file"]
        validate_upload(f)
        return f
