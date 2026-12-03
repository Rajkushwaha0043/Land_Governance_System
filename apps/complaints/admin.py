from django.contrib import admin
from .models import Complaint, CorrectionRequest
admin.site.register(Complaint)
admin.site.register(CorrectionRequest)
