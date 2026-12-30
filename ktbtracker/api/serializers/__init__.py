from typing import Any

from django.urls import reverse
from rest_framework import serializers

from .accounts import UserProfileSerializer, UserSerializer
from .candidates import CandidateSerializer
from .cycles import CycleSerializer
from .requirementsets import RequirementSetSerializer
from .tracking import TrackingSerializer
