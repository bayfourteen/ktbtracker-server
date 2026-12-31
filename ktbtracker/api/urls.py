from django.urls import include, path
from django.utils.translation import gettext_lazy as _
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)
from rest_framework import routers

from ktbtracker.api.views import (
    CandidateViewSet,
    CycleViewSet,
    KTBTrackerAPIRootView,
    LoginViewSet,
    LogoutViewSet,
    RequirementSetViewSet,
    UserProfileViewSet,
    UserViewSet,
)

app_name = "api"


class KTBTrackerRouter(routers.DefaultRouter):
    APIRootView = KTBTrackerAPIRootView
    
    
router = KTBTrackerRouter()
router.register(r"candidates", CandidateViewSet, basename="candidate")
router.register(r"cycles", CycleViewSet, basename="cycle")
router.register(r"login", LoginViewSet, basename="login")
router.register(r"logout", LogoutViewSet, basename="logout")
router.register(r"me", UserProfileViewSet, basename="user_me")
router.register(r"requirementsets", RequirementSetViewSet, basename="requirementset")
router.register(r"users", UserViewSet, basename="user")

urlpatterns = [
    path("", include(router.urls)),
    path("auth/", include("rest_framework.urls")),
    path("schema/", SpectacularAPIView.as_view(), name="schema"),
    path("schema/redoc/", SpectacularRedocView.as_view(), name="redoc"),
    path(
        "schema/swagger-ui/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),
]
