from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, render
from .models import LandParcel, Region

def parcel_detail(request, pk):
    parcel = get_object_or_404(LandParcel.objects.select_related("region"), pk=pk)
    return render(request, "parcel_detail.html", {"parcel": parcel})

def search(request):
    q = request.GET.get("q", "").strip()
    village = request.GET.get("village", "").strip()
    land_type = request.GET.get("land_type", "").strip()
    qs = LandParcel.objects.select_related("region")
    if q:
        qs = qs.filter(Q(survey_number__icontains=q) | Q(parcel_id__icontains=q))
    if village:
        qs = qs.filter(region__village__iexact=village)
    if land_type:
        qs = qs.filter(land_type=land_type)
    paginator = Paginator(qs, 25)
    page = paginator.get_page(request.GET.get("page"))
    villages = Region.objects.values_list("village", flat=True).distinct()
    return render(request, "search.html", {
        "page": page, "q": q, "village": village, "land_type": land_type, "villages": villages,
    })
