from django.urls import reverse
from rest_framework import serializers

from ktbtracker.models import User, UserProfile
from .base import BaseSerializer


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = (
            "id",
            "address_line_1",
            "address_line_2",
            "city",
            "state",
            "postal_code",
            "phone_number",
            "biography",
            "date_of_birth",
            "question_1",
            "question_2",
            "question_3",
            "question_4",
            "avatar",
        )


class UserSerializer(serializers.ModelSerializer):
    related = serializers.SerializerMethodField()
    # -- ORM Relationships --
    profile = UserProfileSerializer(read_only=True)

    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "first_name",
            "last_name",
            "email",
            "is_active",
            "is_staff",
            "is_superuser",
            "last_login",
            "date_joined",
            # -- ORM Relationships --
            "related",
            "profile",
        )

    def get_related(self, obj: User):
        return {
            "profile": reverse("api:user-detail", kwargs={"pk": obj.id}),
        }
