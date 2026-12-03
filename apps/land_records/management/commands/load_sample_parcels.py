"""Load ~20 synthetic parcels around Maheru, Kapurthala, Punjab (Hadbast 84).

These polygons are synthetic. They are clustered near 31.243268 N, 75.685535 E
and marked verification_status="DEMO". Replace them with real cadastral data
from the Punjab Land Records Department before treating them as authoritative.
"""
from decimal import Decimal
from django.contrib.gis.geos import MultiPolygon, Polygon
from django.core.management.base import BaseCommand

from apps.land_records.models import LandParcel, Region

CENTER = (75.685535, 31.243268)  # lon, lat for GEOS
KHASRA = ["2129", "2197", "1307", "722", "3110", "4521", "887", "1550",
          "2761", "3390", "4102", "5018", "640", "1902", "2255",
          "3810", "4477", "5188", "6011", "7022"]
TYPES = ["AGRICULTURAL"] * 12 + ["RESIDENTIAL"] * 6 + ["COMMERCIAL"] * 2
USES = ["Cultivated", "Barren", "Residential plot", "Commercial shop"]

def _square(lon, lat, half=0.0004):
    coords = (
        (lon - half, lat - half),
        (lon + half, lat - half),
        (lon + half, lat + half),
        (lon - half, lat + half),
        (lon - half, lat - half),
    )
    return MultiPolygon(Polygon(coords, srid=4326), srid=4326)

class Command(BaseCommand):
    help = "Load 20 demonstration parcels for Maheru village, Kapurthala, Punjab."

    def handle(self, *args, **opts):
        region, _ = Region.objects.get_or_create(
            state="Punjab", district="Kapurthala",
            tehsil="Phagwara", village="Maheru",
            defaults={"postal_code": "144411"},
        )
        created = 0
        for i, khasra in enumerate(KHASRA, start=1):
            pid = f"PB-KPT-MAH-{i:03d}"
            lon = CENTER[0] + 0.0009 * ((i % 5) - 2)
            lat = CENTER[1] + 0.0009 * ((i // 5) - 2)
            land_type = TYPES[i - 1]
            _, made = LandParcel.objects.get_or_create(
                parcel_id=pid,
                defaults=dict(
                    survey_number=khasra,
                    khasra_number=khasra,
                    recorded_holder=f"Demo Holder {i:02d}",
                    region=region,
                    area_hectares=Decimal("2.5000") if land_type == "AGRICULTURAL" else Decimal("0.0253"),
                    land_type=land_type,
                    land_use=USES[i % len(USES)],
                    boundary=_square(lon, lat),
                    verification_status="DEMO",
                ),
            )
            if made:
                created += 1
        self.stdout.write(self.style.SUCCESS(
            f"Sample parcels: created={created}, total={LandParcel.objects.count()}"))
