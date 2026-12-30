from typing import Any

from django.urls import reverse
from rest_framework import serializers

from ktbtracker.models import Candidate

from .base import BaseSerializer


class CandidateSerializer(BaseSerializer):
    class Meta:
        model = Candidate
        fields = (
            "*",
            "poom",
            "audit",
            "hidden",
            "status",
            "belt_rank",
            "cycle_cont",
            "essays",
            "letters",
            # -- Exam Results --
            "exam_burpees",
            "exam_planks",
            "exam_pull_ups",
            "exam_push_ups",
            "exam_run",
            "exam_sit_ups",
            "exam_written",
            # -- Pre-Exam Results --
            "pre_exam_burpees",
            "pre_exam_planks",
            "pre_exam_pull_ups",
            "pre_exam_push_ups",
            "pre_exam_run",
            "pre_exam_sit_ups",
            "pre_exam_written",
        )

    def get_related(self, obj: Candidate):
        return {
            "cycle": self.reverse("cycle-detail", kwargs={"pk": obj.cycle_id}),
            "user": self.reverse("user-detail", kwargs={"pk": obj.user_id}),
        }
