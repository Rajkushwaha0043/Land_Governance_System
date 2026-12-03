from rest_framework import mixins, viewsets
from rest_framework.permissions import IsAuthenticated
from apps.complaints.models import Complaint, CorrectionRequest
from .serializers import ComplaintSerializer, CorrectionSerializer

class ComplaintViewSet(viewsets.ModelViewSet):
    serializer_class = ComplaintSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        u = self.request.user
        if u.role == "CITIZEN":
            return Complaint.objects.filter(user=u)
        if u.role == "OFFICER":
            return Complaint.objects.filter(assigned_officer=u)
        return Complaint.objects.all()

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

class CorrectionViewSet(
        mixins.ListModelMixin, mixins.CreateModelMixin,
        mixins.RetrieveModelMixin, mixins.UpdateModelMixin,
        viewsets.GenericViewSet):
    serializer_class = CorrectionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        u = self.request.user
        if u.role == "CITIZEN":
            return CorrectionRequest.objects.filter(requested_by=u)
        return CorrectionRequest.objects.all()

    def perform_create(self, serializer):
        serializer.save(requested_by=self.request.user)
