import json
import logging
from functools import cached_property
from pprint import pprint

from django.db.models import QuerySet
from django.http import Http404
from django.shortcuts import render
from django.views.generic import ListView

from apps.candidates.models import Candidate
from apps.cycles.models import Cycle
from apps.ktbtracker.utils import debug

logger = logging.getLogger(__name__)

class CandidatesListView(ListView):
    template_name = "candidates/index.html"
    context_object_name = "candidates"
    paginate_by = 20
    model = Candidate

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

        context["selected_cycle"] = self.cycle.id if self.cycle else None

        # For full page (non-HTMX) requests, add pagination info to context
        if not self.request.htmx:
            page_obj = context.get("page_obj")
            context["elided_range"] = page_obj.paginator.get_elided_page_range(page_obj.number, on_each_side=2, on_ends=1)

        return context

    def render_to_response(self, context, **response_kwargs):
        if self.request.htmx:
            logger.info("HTMX... request detected, rendering candidate selector widget")
            self.template_name = f"candidates/widgets/{self.request.GET.get('widget') or 'selector'}.html#candidate-widget"

        response = super().render_to_response(context, **response_kwargs)
        return response
