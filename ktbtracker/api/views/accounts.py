from rest_framework import viewsets

from ktbtracker.api.serializers import UserProfileSerializer, UserSerializer
from ktbtracker.models import User, UserProfile


class LoginViewSet(viewsets.ModelViewSet):
    pass


class LogoutViewSet(viewsets.ModelViewSet):
    pass


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer


class UserProfileViewSet(viewsets.ModelViewSet):
    serializer_class = UserSerializer

    def get_queryset(self):
        return User.objects.filter(id=self.request.user.id).select_related("profile").all()
