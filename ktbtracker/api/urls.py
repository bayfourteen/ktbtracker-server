from django.urls import include, path
from rest_framework import routers

from ktbtracker.api.views import UserViewSet

router = routers.DefaultRouter()
router.register(r"users", UserViewSet)

urlpatterns = [
    path("", include(router.urls)),
    path("docs/", include("rest_framework.urls"))
]
