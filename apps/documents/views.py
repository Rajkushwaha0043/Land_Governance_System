from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from .forms import LandDocumentForm
from .models import LandDocument

@login_required
def upload(request):
    if request.method == "POST":
        form = LandDocumentForm(request.POST, request.FILES)
        if form.is_valid():
            doc = form.save(commit=False)
            doc.uploaded_by = request.user
            doc.save()
            return redirect("document_list")
    else:
        form = LandDocumentForm()
    return render(request, "documents/upload.html", {"form": form})

@login_required
def document_list(request):
    docs = LandDocument.objects.select_related("parcel").order_by("-uploaded_at")
    return render(request, "documents/list.html", {"documents": docs})
