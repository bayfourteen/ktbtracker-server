from typing import Any

from django.utils.translation import gettext_lazy as _
from drf_spectacular.utils import extend_schema
from rest_framework import viewsets
from rest_framework.request import Request
from rest_framework.response import Response

from ktbtracker.api.serializers import CandidateSerializer
from ktbtracker.models import Candidate


class CandidateViewSet(viewsets.ModelViewSet):
    serializer_class = CandidateSerializer

    def get_queryset(self):
        return Candidate.objects.select_related("cycle", "user").all()

    @extend_schema(
        summary=_("Candidate - List"),
        description=_("List all candidates"),
    )
    def list(self, request: Request, *args: Any, **kwargs: Any) -> Response:
        return super().list(request, *args, **kwargs)
