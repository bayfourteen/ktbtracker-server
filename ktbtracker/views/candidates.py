import json
import logging
from functools import cached_property
from pprint import pprint

from django.db.models import QuerySet
from django.http import Http404
from django.shortcuts import render
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView

from forms.candidates import CandidateForm
from ktbtracker.models import Candidate, Cycle
from ktbtracker.utils import debug

logger = logging.getLogger(__name__)

class CandidatesListView(ListView):
    template_name = "ktbtracker/candidate_list.html"
    context_object_name = "candidates"
    paginate_by = 20
    model = Candidate

    @cached_property
    @debug
    def candidate(self) -> Candidate | None:
        logger.debug(
            f"... CandidatesListView.candidate query(canid)='{self.request.GET.get('canid')}' session(_canid)={self.request.session.get('_canid', None)}"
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
            f"...setup: cycle >>> '{self.request.GET.get('cycle')}' {self.request.session.get('_cycle', None)}"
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

    def get_queryset(self) -> QuerySet:
        queryset = super().get_queryset()
        if self.cycle:
            queryset = queryset.filter(cycle__id=self.cycle.id)
        queryset = queryset.order_by("user__first_name", "user__last_name", "user__username")
        return queryset.select_related("user", "cycle").all()

    @debug
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # If both a cycle and candidate are provided and if they agree, use the provided candidate
        if self.cycle and self.candidate and self.cycle.id == self.candidate.cycle_id or self.candidate and not self.cycle:
            context["selected_canid"] = self.candidate.id

        # For full page (non-HTMX) requests, add "elided_range" to context if pagination is available
        if (page_obj := context.get("page_obj")) and not self.request.htmx:
            context["elided_range"] = list(
                page_obj.paginator.get_elided_page_range(page_obj.number, on_each_side=2, on_ends=1))

        return context

    def render_to_response(self, context, **response_kwargs):
        if self.request.htmx:
            self.template_name = f"ktbtracker/partials/candidate_{self.request.GET.get('widget') or 'select'}.html#candidate-widget"

        response = super().render_to_response(context, **response_kwargs)
        return response


class CandidateCreateView(CreateView):
    template_name = "ktbtracker/candidate_form.html"
    context_object_name = "candidates"
    model = Candidate

    @debug
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # For full page (non-HTMX) requests, add "elided_range" to context if pagination is available
        if (page_obj := context.get("page_obj")) and not self.request.htmx:
            context["elided_range"] = list(
                page_obj.paginator.get_elided_page_range(page_obj.number, on_each_side=2, on_ends=1))

        return context

    def render_to_response(self, context, **response_kwargs):
        if self.request.htmx:
            self.template_name = f"ktbtracker/partials/candidate_{self.request.GET.get('widget') or 'select'}.html#candidate-widget"

        response = super().render_to_response(context, **response_kwargs)
        return response


class CandidateUpdateView(UpdateView):
    template_name = "ktbtracker/candidate_form.html"
    form_class = CandidateForm
    model = Candidate

    def get_success_url(self):
        return reverse_lazy("ktbtracker:candidate-list")