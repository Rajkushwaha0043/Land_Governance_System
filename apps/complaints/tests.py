from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.contrib.gis.geos import Polygon, MultiPolygon
from apps.land_records.models import LandParcel, Region
from apps.complaints.models import Complaint, CorrectionRequest

User = get_user_model()

class SecurityAndWorkflowTests(TestCase):
    def setUp(self):
        # 1. Create a Region
        self.region = Region.objects.create(
            state="Punjab", district="Kapurthala", tehsil="Phagwara", village="Maheru"
        )
        
        # 2. Create a Land Parcel
        poly = Polygon(((75.68, 31.24), (75.69, 31.24), (75.69, 31.25), (75.68, 31.25), (75.68, 31.24)))
        self.parcel = LandParcel.objects.create(
            parcel_id="PB-TEST-001", survey_number="9999", region=self.region,
            boundary=MultiPolygon(poly, srid=4326), land_type="AGRICULTURAL"
        )

        # 3. Create Users
        self.citizen1 = User.objects.create_user(username="citizen1", password="pw", role="CITIZEN")
        self.citizen2 = User.objects.create_user(username="citizen2", password="pw", role="CITIZEN")
        self.officer = User.objects.create_user(username="officer1", password="pw", role="OFFICER")
        self.admin = User.objects.create_user(username="admin1", password="pw", role="ADMIN")

        # 4. Create a Complaint and Correction Request
        self.complaint = Complaint.objects.create(
            user=self.citizen1, parcel=self.parcel, description="Test issue", status="SUBMITTED"
        )
        self.correction = CorrectionRequest.objects.create(
            parcel=self.parcel, requested_by=self.citizen1, 
            field_to_correct="recorded_holder", proposed_value="New Name"
        )

    def test_citizen_cannot_see_other_citizen_complaints(self):
        """Test that Citizen 2 cannot see Citizen 1's complaints via the API or UI."""
        self.client.login(username="citizen2", password="pw")
        response = self.client.get(reverse('complaint_list'))
        # The complaint should not be in the response context
        self.assertNotIn(self.complaint, response.context['complaints'])

    def test_citizen_cannot_approve_correction(self):
        """Test that a Citizen cannot approve a Correction Request (RBAC)."""
        self.client.login(username="citizen1", password="pw")
        # Attempt to POST an approval
        response = self.client.post(reverse('correction_detail', args=[self.correction.pk]), {
            'action': 'approve', 'remarks': 'I am hacking this'
        })
        # The status should remain SUBMITTED, not APPROVED
        self.correction.refresh_from_db()
        self.assertEqual(self.correction.status, "SUBMITTED")

    def test_officer_can_approve_correction(self):
        """Test that an Officer CAN approve a Correction Request."""
        self.client.login(username="officer1", password="pw")
        response = self.client.post(reverse('correction_detail', args=[self.correction.pk]), {
            'action': 'approve', 'remarks': 'Looks good'
        })
        self.correction.refresh_from_db()
        self.assertEqual(self.correction.status, "APPROVED")
        self.assertEqual(self.correction.reviewed_by, self.officer)

    def test_admin_can_apply_approved_correction(self):
        """Test that an Admin can apply an approved correction to the database."""
        self.correction.status = "APPROVED"
        self.correction.save()
        
        self.client.login(username="admin1", password="pw")
        response = self.client.post(reverse('correction_detail', args=[self.correction.pk]), {
            'action': 'apply', 'admin_remarks': 'Applied by admin'
        })
        
        self.correction.refresh_from_db()
        self.parcel.refresh_from_db()
        
        # Check if both the parcel updated AND the request status updated
        self.assertEqual(self.correction.status, "APPLIED")
        self.assertEqual(self.parcel.recorded_holder, "New Name")


class GISApiTests(TestCase):
    def setUp(self):
        self.region = Region.objects.create(state="Punjab", district="Kapurthala", tehsil="Phagwara", village="Maheru")
        # Parcel inside the bbox
        poly_in = Polygon(((75.68, 31.24), (75.69, 31.24), (75.69, 31.25), (75.68, 31.25), (75.68, 31.24)))
        LandParcel.objects.create(parcel_id="IN-001", survey_number="1", region=self.region, boundary=MultiPolygon(poly_in, srid=4326))
        
        # Parcel outside the bbox (far away)
        poly_out = Polygon(((76.00, 32.00), (76.01, 32.00), (76.01, 32.01), (76.00, 32.01), (76.00, 32.00)))
        LandParcel.objects.create(parcel_id="OUT-001", survey_number="2", region=self.region, boundary=MultiPolygon(poly_out, srid=4326))

    def test_gis_bbox_filtering(self):
        """Test that the GIS API only returns parcels inside the bounding box."""
        # Bbox covering the first parcel but not the second
        bbox = "75.60,31.20,75.80,31.30"
        response = self.client.get(f'/api/gis/parcels/?bbox={bbox}')
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        
        # We expect the paginated response
        features = data.get('results', data).get('features', [])
        self.assertEqual(len(features), 1)
        self.assertEqual(features[0]['properties']['parcel_id'], "IN-001")