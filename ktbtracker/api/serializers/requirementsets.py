from rest_framework import serializers

from ktbtracker.models import RequirementSet


class RequirementSetSerializer(serializers.HyperlinkedModelSerializer):

    class Meta:
        model = RequirementSet
        fields = (
            "id",
            "title",
            "alias",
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
            "created_by",
            "created",
            "modified_by",
            "modified",
        )
