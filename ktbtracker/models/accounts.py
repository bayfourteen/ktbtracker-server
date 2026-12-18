from django.contrib.auth.models import AbstractUser
from django.db import models
from django.forms.models import ModelChoiceField


class User(AbstractUser):

    def __str__(self):
        return f"{self.last_name + ', ' if self.last_name else ''}{self.first_name} ({self.username})"


class UserProfile(models.Model):
    # -- User Profile Fields --
    # --- Address and Contact Information ---
    address_line_1 = models.CharField(max_length=100, blank=True, null=True)
    address_line_2 = models.CharField(max_length=100, blank=True, null=True)
    city = models.CharField(max_length=100, blank=True, null=True)
    state = models.CharField(max_length=100, blank=True, null=True)
    postal_code = models.CharField(max_length=20, blank=True, null=True)
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    # -- Personal Information ---
    biography = models.TextField(blank=True, null=True)
    date_of_birth = models.DateField(blank=True, null=True)
    question_1 = models.TextField(blank=True, null=True)
    question_2 = models.TextField(blank=True, null=True)
    question_3 = models.TextField(blank=True, null=True)
    question_4 = models.TextField(blank=True, null=True)
    # --- Avatar Field ---
    avatar = models.ImageField(upload_to="avatars/", blank=True, null=True)
    # -- ORM Relationships --
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")


class UserChoiceField(ModelChoiceField):
    def label_from_instance(self, obj: User):
        return f"{obj.last_name + ', ' if obj.last_name else ''}{obj.first_name} ({obj.username})"
