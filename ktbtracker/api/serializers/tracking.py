from typing import Any

from django.urls import reverse
from rest_framework import serializers

from ktbtracker.models import Tracking

from .base import BaseSerializer


class TrackingSerializer(BaseSerializer):

    class Meta:
        model = Tracking
        fields = (
            "*",
            "tracking_date",
            "burpees",
            "class_dream_team",
            "class_hyper_pro",
            "class_master_q",
            "class_pmaa",
            "class_saturday",
            "class_weekday",
            "journals",
            "jumps",
            "kicks",
            "leadership",
            "leadership2",
            "meditation",
            "mentee",
            "mentor",
            "miles",
            "planks",
            "poomsae",
            "pull_ups",
            "push_ups",
            "raok",
            "rolls_falls",
            "self_defense",
            "sit_ups",
            "sparring",
        )

    def get_related(self, obj: Tracking):
        return {
            "candidate": self.reverse("candidate-detail", kwargs={"pk": obj.candidate_id}),
        }