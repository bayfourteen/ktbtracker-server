import logging
from functools import cached_property

from django.shortcuts import render
from django.urls import reverse_lazy
from django.views.generic import CreateView, ListView, UpdateView

from forms.cylces import CycleForm
from ktbtracker.models import Cycle
from ktbtracker.utils import debug

logger = logging.getLogger(__name__)


class CyclesListView(ListView):
    template_name = "ktbtracker/cycle_list.html"
    context_object_name = "cycles"
    ordering = ("-cycle_start",)
    model = Cycle

    @cached_property
    def cycle(self) -> Cycle | None:
        logger.debug(
            f"...setup: cycle >>> '{self.request.GET.get('cycle')}' {self.request.session.get('_cycle', None)}"
        )
        # Cache (or clear) the selected cycle in the session for use in other views
        if self.request.GET.get("cycle") not in [None, "", "0"]:
            _cycle = Cycle.objects.filter(
                id=int(self.request.GET.get("cycle", 0))
            ).first()
        elif self.request.GET.get("cycle") in ["", "0"]:
            logger.debug("...setup: cycle >>> clearing session")
            self.request.session.pop("_cycle", None)
            _cycle = None
        else:
            if self.request.session.get("_cycle", None):
                _cycle = Cycle.objects.filter(
                    id=int(self.request.session.get("_cycle", 0))
                ).first()
            else:
                _cycle = None
        logger.debug(f"...setup: cycle >>> {_cycle}")
        if _cycle:
            self.request.session["_cycle"] = _cycle.id
            return _cycle

        return None

    @debug
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["selected_cycle"] = self.cycle.id if self.cycle else None

        # For full page (non-HTMX) requests, add "elided_range" to context if pagination is available
        if (page_obj := context.get("page_obj")) and not self.request.htmx:
            context["elided_range"] = list(
                page_obj.paginator.get_elided_page_range(page_obj.number, on_each_side=2, on_ends=1))

        return context

    def get_paginate_by(self, queryset):
        if self.request.htmx:
            return None
        return 20

    @debug
    def render_to_response(self, context, **response_kwargs):
        if self.request.htmx:
            self.template_name = f"ktbtracker/partials/cycle_{self.request.GET.get('widget') or 'selector'}.html#cycle-widget"

        response = super().render_to_response(context, **response_kwargs)
        return response


class CycleCreateView(CreateView):
    template_name = "ktbtracker/cycle_form.html"
    context_object_name = "cycle"
    model = Cycle

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["form"] = self.get_form()
        return context
    
    
class CycleUpdateView(UpdateView):
    template_name = "ktbtracker/cycle_form.html"
    form_class = CycleForm
    model = Cycle

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["form"] = self.get_form()
        return context

    def get_success_url(self):
        return reverse_lazy("ktbtracker:cycle-edit", kwargs={"pk": self.object.pk})