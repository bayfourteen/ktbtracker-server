from rest_framework import viewsets

from ktbtracker.api.serializers import CycleSerializer
from ktbtracker.models import Cycle


class CycleViewSet(viewsets.ModelViewSet):
    queryset = Cycle.objects.all()
    serializer_class = CycleSerializer
