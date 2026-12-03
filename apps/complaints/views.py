from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages
from .forms import ComplaintForm, CorrectionForm
from .models import Complaint, CorrectionRequest
from django.contrib.auth import get_user_model # Add this at the top of the file if missing


@login_required
def complaint_list(request):
    if request.user.role == "CITIZEN":
        qs = Complaint.objects.filter(user=request.user)
    elif request.user.role == "OFFICER":
        # Officers see complaints assigned to them, OR unassigned complaints
        qs = Complaint.objects.filter(assigned_officer=request.user) | Complaint.objects.filter(assigned_officer__isnull=True)
    else:
        qs = Complaint.objects.all()
    return render(request, "complaints/list.html", {"complaints": qs.select_related("parcel").distinct()})

@login_required
def complaint_create(request):
    if request.method == "POST":
        form = ComplaintForm(request.POST)
        if form.is_valid():
            c = form.save(commit=False)
            c.user = request.user
            c.save()
            messages.success(request, f"Complaint submitted! Your tracking number is {c.complaint_number}")
            return redirect("complaint_detail", pk=c.pk)
    else:
        form = ComplaintForm()
    return render(request, "complaints/form.html", {"form": form})

@login_required
def complaint_detail(request, pk):
    User = get_user_model()
    c = get_object_or_404(Complaint.objects.select_related("parcel"), pk=pk)
    
    # Security Check: Citizens can only see their own
    if request.user.role == "CITIZEN" and c.user != request.user:
        messages.error(request, "Unauthorized access.")
        return redirect("complaint_list")

    if request.method == "POST" and request.user.role in ["OFFICER", "ADMIN"]:
        action = request.POST.get("action")
        
        if action == "assign_self":
            c.assigned_officer = request.user
            c.status = "IN_PROGRESS"
            c.save()
            messages.success(request, "Complaint assigned to you.")
            
        elif action == "assign_other":
            # Admin assigning to a specific user
            officer_id = request.POST.get("officer_id")
            if officer_id:
                officer = User.objects.get(id=officer_id)
                c.assigned_officer = officer
                c.status = "ASSIGNED"
                c.save()
                messages.success(request, f"Complaint assigned to {officer.username}.")
                
        elif action == "update_status":
            c.status = request.POST.get("status")
            c.officer_remarks = request.POST.get("remarks", "")
            c.save()
            messages.success(request, "Complaint status updated.")
            
        return redirect("complaint_detail", pk=c.pk)

    # Get list of all officers for the admin dropdown
    officers = User.objects.filter(role__in=["OFFICER", "ADMIN"])

    return render(request, "complaints/detail.html", {
        "complaint": c,
        "officers": officers
    })


# --- CORRECTION REQUESTS WORKFLOW ---

@login_required
def correction_list(request):
    if request.user.role == "CITIZEN":
        qs = CorrectionRequest.objects.filter(requested_by=request.user)
    elif request.user.role == "OFFICER":
        # Officers see submitted requests that need review
        qs = CorrectionRequest.objects.filter(status="SUBMITTED")
    else:
        # Admins see approved requests that need applying
        qs = CorrectionRequest.objects.filter(status__in=["SUBMITTED", "APPROVED"])
    
    return render(request, "corrections/list.html", {"corrections": qs.select_related("parcel")})

@login_required
def correction_create(request):
    if request.user.role != "CITIZEN":
        messages.error(request, "Only citizens can submit correction requests.")
        return redirect("correction_list")

    if request.method == "POST":
        form = CorrectionForm(request.POST, request.FILES)
        if form.is_valid():
            cr = form.save(commit=False)
            cr.requested_by = request.user
            cr.save()
            messages.success(request, "Correction request submitted successfully.")
            return redirect("correction_list")
    else:
        form = CorrectionForm()
    return render(request, "corrections/form.html", {"form": form})

@login_required
def correction_detail(request, pk):
    cr = get_object_or_404(CorrectionRequest, pk=pk)
    
    # Security: Citizens can only see their own requests
    if request.user.role == "CITIZEN" and cr.requested_by != request.user:
        messages.error(request, "Unauthorized access.")
        return redirect("correction_list")

    if request.method == "POST":
        action = request.POST.get("action")
        
        # OFFICER ACTIONS
        if request.user.role == "OFFICER" and cr.status == "SUBMITTED":
            if action == "approve":
                cr.status = "APPROVED"
                cr.reviewed_by = request.user
                cr.review_remarks = request.POST.get("remarks", "")
                cr.save()
                messages.success(request, "Request approved and sent to Admin for application.")
            elif action == "reject":
                cr.status = "REJECTED"
                cr.reviewed_by = request.user
                cr.review_remarks = request.POST.get("remarks", "")
                cr.save()
                messages.warning(request, "Request rejected.")
                
        # ADMIN ACTIONS
        elif request.user.role == "ADMIN" and cr.status == "APPROVED":
            if action == "apply":
                # Here we actually update the LandParcel
                parcel = cr.parcel
                field = cr.field_to_correct
                
                # Dynamically set the field (with basic security checks)
                if hasattr(parcel, field) and field != "id" and field != "boundary":
                    setattr(parcel, field, cr.proposed_value)
                    parcel.save()
                    cr.status = "APPLIED"
                    cr.admin_remarks = request.POST.get("admin_remarks", "")
                    cr.save()
                    messages.success(request, f"Record updated! {field} changed to {cr.proposed_value}.")
                else:
                    messages.error(request, "Invalid field. Cannot update boundary or ID via this form.")
                    
        return redirect("correction_detail", pk=cr.pk)

    return render(request, "corrections/detail.html", {"cr": cr})