from django.contrib.gis.geos import Polygon
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from apps.land_records.models import LandParcel
from .serializers import ParcelGeoSerializer

class ParcelViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = LandParcel.objects.select_related("region")
    serializer_class = ParcelGeoSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["land_type"]

    def get_queryset(self):
        qs = super().get_queryset()
        bbox = self.request.query_params.get("bbox")
        if bbox:
            try:
                minx, miny, maxx, maxy = [float(v) for v in bbox.split(",")]
                b = Polygon.from_bbox((minx, miny, maxx, maxy))
                b.srid = 4326
                qs = qs.filter(boundary__intersects=b)
            except (ValueError, TypeError):
                pass
        village = self.request.query_params.get("village")
        if village:
            qs = qs.filter(region__village__iexact=village)
        return qs

    @action(detail=False, methods=["get"], url_path="search")
    def search(self, request):
        q = request.query_params.get("q", "").strip()
        if not q:
            return Response({"type": "FeatureCollection", "features": []})
        qs = self.get_queryset().filter(
            models_Q_survey_or_parcel(q)
        )
        return Response(ParcelGeoSerializer(qs.distinct(), many=True).data)

def models_Q_survey_or_parcel(q):
    from django.db.models import Q
    return Q(survey_number__icontains=q) | Q(parcel_id__icontains=q)
