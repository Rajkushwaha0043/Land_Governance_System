import os
from django.core.exceptions import ValidationError

ALLOWED_EXT = {".pdf", ".jpg", ".jpeg", ".png"}
MAX_SIZE = 10 * 1024 * 1024  # 10 MB

def validate_upload(f):
    ext = os.path.splitext(f.name)[1].lower()
    if ext not in ALLOWED_EXT:
        raise ValidationError(f"Unsupported extension: {ext}")
    if f.size > MAX_SIZE:
        raise ValidationError("File exceeds 10 MB.")
