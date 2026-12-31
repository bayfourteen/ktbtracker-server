from django.utils.translation import gettext_lazy as _
from rest_framework import routers


class KTBTrackerAPIRootView(routers.APIRootView):
    def get_view_name(self):
        return _("REST API")
