from rest_framework import viewsets

from ktbtracker.api.serializers import UserSerializer
from ktbtracker.models import User


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
