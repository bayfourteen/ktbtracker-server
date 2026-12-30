from rest_framework import viewsets

from ktbtracker.api.serializers import TrackingSerializer
from ktbtracker.models import Tracking


class TrackingViewSet(viewsets.ModelViewSet):
    queryset = Tracking.objects.all()
    serializer_class = TrackingSerializer
