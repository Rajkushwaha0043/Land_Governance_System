from django.contrib.auth import get_user_model
from django.db.models import Count, Sum
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from apps.land_records.models import LandParcel, Region
from apps.complaints.models import Complaint, CorrectionRequest

User = get_user_model()

@api_view(["GET"])
@permission_classes([AllowAny])
def statistics(request):
    # Count pending complaints
    pending_c = Complaint.objects.exclude(status__in=["RESOLVED", "REJECTED"]).count()
    
    # Count pending corrections
    pending_corr = CorrectionRequest.objects.filter(status__in=["SUBMITTED", "APPROVED"]).count()
    
    total_area = LandParcel.objects.aggregate(s=Sum("area_hectares"))["s"] or 0

    return Response({
        "total_parcels": LandParcel.objects.count(),
        "total_users": User.objects.count(),
        "total_villages": Region.objects.values("village").distinct().count(),
        "total_area_hectares": float(total_area),
        "pending_complaints": pending_c + pending_corr,
        "resolved_complaints": Complaint.objects.filter(status="RESOLVED").count(),
        "pending_corrections": pending_corr,
    })

@api_view(["GET"])
@permission_classes([AllowAny])
def land_distribution(request):
    rows = (LandParcel.objects.values("land_type")
            .annotate(c=Count("id")).order_by("land_type"))
    return Response({"labels": [r["land_type"] for r in rows],
                     "values": [r["c"] for r in rows]})

@api_view(["GET"])
@permission_classes([AllowAny])
def complaint_statistics(request):
    rows = (Complaint.objects.values("status")
            .annotate(c=Count("id")).order_by("status"))
    return Response({"labels": [r["status"] for r in rows],
                     "values": [r["c"] for r in rows]})