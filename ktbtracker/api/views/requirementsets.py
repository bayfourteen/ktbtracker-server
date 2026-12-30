from rest_framework import viewsets

from ktbtracker.api.serializers import RequirementSetSerializer
from ktbtracker.models import RequirementSet


class RequirementSetViewSet(viewsets.ModelViewSet):
    queryset = RequirementSet.objects.all()
    serializer_class = RequirementSetSerializer
