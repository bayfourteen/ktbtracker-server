import logging
from functools import cached_property

from django.contrib.auth.views import (
    LoginView,
    LogoutView,
    PasswordChangeDoneView,
    PasswordChangeView,
    PasswordResetCompleteView,
    PasswordResetConfirmView,
    PasswordResetDoneView,
    PasswordResetView,
)
from django.views.decorators.csrf import csrf_exempt
from django.views.generic import ListView

from ktbtracker.forms import KTBAuthenticationForm
from ktbtracker.models import User
from ktbtracker.utils import debug

logger = logging.getLogger(__name__)

class AccountsLoginView(LoginView):
    template_name = "registration/login.html"
    form_class = KTBAuthenticationForm

    def get_context_data(self, **kwargs):

        context = super().get_context_data(**kwargs)
        context["next_url"] = self.request.GET.get("next_url")
        context["error"] = None
        context["page_background"] = "bg-primary"

        return context


class AccountsLogoutView(LogoutView):
    pass


class AccountsPasswordChangeView(PasswordChangeView):
    pass


class AccountsPasswordChangeDoneView(PasswordChangeDoneView):
    pass


class AccountsPasswordResetView(PasswordResetView):
    pass


class AccountsPasswordResetDoneView(PasswordResetDoneView):
    pass


class AccountsPasswordResetConfirmView(PasswordResetConfirmView):
    pass


class AccountsPasswordResetCompleteView(PasswordResetCompleteView):
    pass


class AccountsUserListView(ListView):
    template_name = "ktbtracker/user_list.html"
    context_object_name = "users"
    model = User


    @cached_property
    @debug
    def user(self) -> User | None:
        logger.debug(
            f"... AccountsUserListView.user query(user)='{self.request.GET.get('user')}' session(_user)={self.request.session.get('_user', None)}"
        )
        # If a valid user identifier is found in the GET parameters, attempt to retrieve the matching user model
        if self.request.GET.get("user") not in [None, "", "0"]:
            if self.request.GET.get("user").isdigit():
                _user = (
                    User.objects
                    .filter(id=int(self.request.GET.get("user", 0)))
                    .first()
                )
            else:
                _user = (
                    User.objects
                    .filter(username=self.request.GET.get("user", 0))
                    .first()
                )
        # If an empty string ("") or "0" is found in the GET parameters, clear the user from the session
        elif self.request.GET.get("user") in ["", "0"]:
            self.request.session.pop("_user", None)
            _user = None
        # No user identifier is found in the GET parameters, attempt to retrieve the candidate user from the session
        else:
            if self.request.session.get("_user", None):
                _user = (
                    User.objects
                    .filter(id=int(self.request.session.get("_user", 0)))
                    .first()
                )
            else:
                _user = None

        if _user:
            self.request.session["_user"] = _user.id
            return _user

        return None

    def get_queryset(self):
        queryset = super().get_queryset()
        return queryset.order_by("first_name", "last_name", "username")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["selected_user"] = self.user.id if self.user else None

        return context

    def render_to_response(self, context, **response_kwargs):
        if self.request.htmx:
            self.template_name = f"ktbtracker/partials/user_{self.request.GET.get('widget') or 'select'}.html#user-widget"

        return super().render_to_response(context, **response_kwargs)
