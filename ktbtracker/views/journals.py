import datetime
import logging
from functools import cached_property

from bs4 import BeautifulSoup
from django.forms.models import model_to_dict
from django.http import HttpResponse
from django.shortcuts import render
from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView, FormView, ListView, UpdateView
from django_htmx.http import HttpResponseClientRefresh, trigger_client_event

from ktbtracker.forms import JournalForm
from ktbtracker.models import Candidate, Cycle, JournalPost, User
from ktbtracker.utils import debug

logger = logging.getLogger(__name__)

class JournalsListView(ListView):
    template_name = "ktbtracker/journalpost_list.html"
    context_object_name = "journals"
    ordering = ["-created"]
    paginate_by = 20
    model = JournalPost

    @cached_property
    @debug
    def candidate(self) -> Candidate | None:
        logger.debug(
            f"... JournalsListView.candidate query(canid)='{self.request.GET.get('canid')}' session(_canid)={self.request.session.get('_canid', None)}"
        )
        # If a valid candidate identifier is found in the GET parameters, attempt to retrieve the matching candidate model
        if self.request.GET.get("canid") not in [None, "", "0"]:
            _candidate = (
                Candidate.objects.select_related("cycle", "user")
                .filter(id=int(self.request.GET.get("canid", 0)))
                .first()
            )
        # If an empty string ("") or "0" is found in the GET parameters, clear the candidate from the session
        elif self.request.GET.get("canid") in ["", "0"]:
            self.request.session.pop("_canid", None)
            _candidate = None
        # No candidate identifier is found in the GET parameters, attempt to retrieve the candidate model from the session
        else:
            if self.request.session.get("_canid", None):
                _candidate = (
                    Candidate.objects.select_related("cycle", "user")
                    .filter(id=int(self.request.session.get("_canid", 0)))
                    .first()
                )
            else:
                _candidate = None

        if _candidate:
            self.request.session["_canid"] = _candidate.id
            return _candidate

        return None

    @cached_property
    @debug
    def cycle(self) -> Cycle | None:
        """
        Returns the selected cycle model based on the request's GET parameters or session data, or None if no cycle is
        selected.

        If a valid cycle identifier ("cycle") is found in the GET parameters, it is cached in the session and the matching
        cycle model is returned. If an empty string ("") or "0" is found in the GET parameters, the cycle is cleared from
        the session, and no cycle record is returned (None).

        If no cycle identifier ("cycle") is found in the GET parameters, the cycle identifier is taken from the session
        if it exists, and the matching cycle model is returned.

        If no matching cycle model is found, None is returned.
        """
        logger.debug(
            f"... JournalsListView.cycle query(cycle)='{self.request.GET.get('cycle')}' session(_cycle)={self.request.session.get('_cycle', None)}"
        )
        # If a valid cycle identifier is found in the GET parameters, attempt to retrieve the matching cycle model
        if self.request.GET.get("cycle") not in [None, "", "0"]:
            _cycle = Cycle.objects.filter(
                id=int(self.request.GET.get("cycle", 0))
            ).first()
        # If an empty string ("") or "0" is found in the GET parameters, clear the cycle from the session
        elif self.request.GET.get("cycle") in ["", "0"]:
            self.request.session.pop("_cycle", None)
            _cycle = None
        # No cycle identifier is found in the GET parameters, attempt to retrieve the cycle model from the session
        else:
            if self.request.session.get("_cycle", None):
                _cycle = Cycle.objects.filter(
                    id=int(self.request.session.get("_cycle", 0))
                ).first()
            else:
                _cycle = Cycle.objects.order_by("-cycle_start").first()

        # If a matching cycle model is found, cache it in the session and return it, otherwise return None
        if _cycle:
            self.request.session["_cycle"] = _cycle.id
            return _cycle

        return None

    @cached_property
    @debug
    def user(self) -> User | None:
        logger.debug(
            f"... JournalsListView.user query(user)='{self.request.GET.get('user')}' session(_user)={self.request.session.get('_user', None)}"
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

    @debug
    def get_queryset(self):
        queryset = super().get_queryset()
        # If a cycle is provided, restrict the journal posts to that cycle only
        if self.cycle:
            queryset = queryset.filter(
                created__gte=self.cycle.cycle_pre_start or self.cycle.cycle_start,
                created__lte=self.cycle.cycle_post_end or self.cycle.cycle_end
            )
        if self.user:
            queryset = queryset.filter(created_by=self.user.id)
        return queryset.filter(published=True).all()

    @debug
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["selected_user"] = self.user.id if self.user else None
        context["selected_cycle"] = self.cycle.id if self.cycle else None

        # If pagination is available, add "elided_range" to the context
        if page_obj := context.get("page_obj"):
            context["elided_range"] = list(
                page_obj.paginator.get_elided_page_range(page_obj.number, on_each_side=2, on_ends=1))

        return context

    def render_to_response(self, context, **response_kwargs):
        response = super().render_to_response(context, **response_kwargs)
        if self.request.htmx:
            self.template_name += "#journals-list"
            response = HttpResponseClientRefresh()
            return response

        return response

class JournalsAddView(CreateView):
    template_name = "ktbtracker/journalpost_form.html"
    form_class = JournalForm
    model = JournalPost


class JournalsEditView(UpdateView):
    template_name = "ktbtracker/journalpost_form.html"
    success_url = ""
    form_class = JournalForm
    model = JournalPost

    @debug
    def get_initial(self):
        initial = super().get_initial()
        initial["content"] = (BeautifulSoup(self.object.content, "html.parser")
                              .get_text(separator="\n", strip=True))
        return initial

    @debug
    def form_valid(self, form: JournalForm) -> HttpResponse:
        form.instance.content = (BeautifulSoup(form.instance.content, "html.parser")
                                 .get_text(separator="\n", strip=True))
        form.instance.modified = datetime.datetime.now(datetime.UTC)
        form.instance.modified_by = self.request.user.id
        self.object = form.save()
        if self.request.htmx:
            response = HttpResponseClientRefresh()  # HttpResponseClientRefresh()
            return trigger_client_event(response, "closeEditor")

        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy("ktbtracker:journalpost-edit", kwargs={"pk": self.object.pk})