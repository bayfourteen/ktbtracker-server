from typing import Any

from django.urls import reverse
from rest_framework import serializers

from ktbtracker.models import Cycle

from .base import BaseSerializer


class CycleSerializer(BaseSerializer):

    class Meta:
        model = Cycle
        fields = (
            "*",
            "title",
            "alias",
            "cycle_start",
            "cycle_end",
            "cycle_pre_start",
            "cycle_post_end",
            "cycle_week_start",
            "requirements_id",
        )

    def get_related(self, obj: Cycle):
        return {
            "requirements": self.reverse("api:requirementset-detail", kwargs={"pk": obj.requirements_id}),
        }