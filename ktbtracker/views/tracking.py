import logging
from collections import defaultdict
from datetime import date, datetime, time, timedelta, timezone, tzinfo
from functools import cached_property
from zoneinfo import ZoneInfo

from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count, Q, QuerySet
from django.db.models.functions import TruncDate
from django.forms.models import model_to_dict
from django.http import Http404, HttpResponse
from django.shortcuts import render
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import CreateView, FormView, ListView, UpdateView
from django_htmx.http import HttpResponseClientRefresh, trigger_client_event

from ktbtracker.forms import TrackingForm
from ktbtracker.models import (
    Candidate,
    Cycle,
    CycleWeek,
    JournalPost,
    Requirements,
    Tracking,
    TrackingStatistics,
)
from ktbtracker.utils import debug

logger = logging.getLogger(__name__)

# TRACKING_NAMES = OrderedDict({e.key: e.title for e in Requirements})


@debug
def calculate_tracking_totals(
    candidate: Candidate, cycle_week: CycleWeek | None = None
) -> dict[str, float]:
    tracking_totals = {}
    candidate_tracking = Tracking.objects.filter(
        candidate=candidate,
        tracking_date_range=(
            cycle_week.start if cycle_week else candidate.cycle.cycle_start,
            cycle_week.end if cycle_week else candidate.cycle.cycle_end,
        ),
    ).values_list()

    for name in Requirements.TRACKING_NAMES().keys():
        tracking_totals[name] = sum([t.get(name, 0) for t in candidate_tracking])

    return tracking_totals


@debug
def calculate_statistics(candidate: Candidate, cycle_week: CycleWeek | None = None):
    tracking_statistics = {}
    tracking_totals = calculate_tracking_totals(candidate, cycle_week)


@debug
def calculate_full_statistics(candidate: Candidate):
    full_statistics = {}
    full_tracking = Tracking.objects.filter(
        candidate=candidate,
        tracking_date__range=(
            candidate.cycle.cycle_start,
            candidate.cycle.cycle_end + timedelta(days=1),
        ),
    ).values_list()
    for name in Requirements.TRACKING_NAMES():
        full_statistics[name] = [t.get(name, 0) for t in full_tracking]


class TrackingBaseView(LoginRequiredMixin, View):
    @cached_property
    def candidate(self) -> Candidate | None:
        # Cache (or clear) the selected candidate in the session for use in other views
        if self.request.GET.get("canid") not in [None, "", "0"]:
            _candidate = (
                Candidate.objects.select_related("cycle", "user")
                .filter(id=int(self.request.GET.get("canid", 0)))
                .first()
            )
        else:
            if self.request.session.get("_canid", None):
                _candidate = (
                    Candidate.objects.select_related("cycle", "user")
                    .filter(id=int(self.request.session.get("_canid", 0)))
                    .first()
                )
            else:
                _candidate = (
                    Candidate.objects.select_related("cycle", "user")
                    .filter(user__id=self.request.user.id)
                    .order_by("-id")
                    .first()
                )

        if _candidate:
            self.request.session["_candidate"] = _candidate.id
            return _candidate

        return None

    @cached_property
    def cycle(self) -> Cycle:
        logger.debug(
            f"...setup: cycle >>> '{self.request.GET.get('cycle')}' {self.request.session.get('_cycle', None)}"
        )
        # Cache (or clear) the selected cycle in the session for use in other views
        if self.request.GET.get("cycle") not in [None, "", "0"]:
            _cycle = Cycle.objects.filter(
                id=int(self.request.GET.get("cycle", 0))
            ).first()
        elif self.request.GET.get("cycle") in ["", "0"]:
            _cycle = Cycle.objects.order_by("-cycle_start").first()
            self.request.session.pop("_cycle", None)
        else:
            if self.request.session.get("_cycle", None):
                _cycle = Cycle.objects.filter(
                    id=int(self.request.session.get("_cycle", 0))
                ).first()
            else:
                _cycle = Cycle.objects.order_by("-cycle_start").first()

        if _cycle:
            self.request.session["_cycle"] = _cycle.id
            return _cycle

        raise Http404("Cycle not found.")

    @cached_property
    @debug
    def tracking_date(self) -> date | None:
        if self.request.GET.get("trackingDate") not in [None, "", "0"]:
            try:
                _tracking_date = date.fromisoformat(
                    self.request.GET.get("trackingDate", "")
                )
                self.request.session["_tracking_date"] = _tracking_date.isoformat()
                return _tracking_date
            except ValueError:
                pass

        if self.request.session.get("_tracking_date", None):
            try:
                _tracking_date = date.fromisoformat(
                    self.request.session.get("_tracking_date", "")
                )
                return _tracking_date
            except ValueError:
                self.request.session.pop("_tracking_date", None)

        return None

    @cached_property
    def tracking_week(self) -> CycleWeek:
        if self.request.GET.get("week") not in [None, "", "0"]:
            try:
                week_idx = int(self.request.GET.get("week", 0))
                _tracking_week = self.cycle.cycle_week(
                    week_idx if week_idx <= 0 else week_idx - 1
                )
                self.request.session["_week"] = (
                    _tracking_week.week
                    if _tracking_week.week < 0
                    else _tracking_week.week + 1
                )
                return _tracking_week
            except ValueError:
                pass

        if self.request.session.get("_week", None):
            try:
                week_idx = int(self.request.session.get("_week", 0))
                _tracking_week = self.cycle.cycle_week(
                    week_idx if week_idx <= 0 else week_idx - 1
                )
                return _tracking_week
            except ValueError:
                self.request.session.pop("_week", None)

        return self.cycle.cycle_week_of(
            self.tracking_date or datetime.now(ZoneInfo("America/New_York")).date()
        )


class TrackingListView(TrackingBaseView, ListView):
    template_name = "ktbtracker/tracking_list.html"
    model = Tracking
    _cycle = None

    @debug
    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        if request.htmx:
            self.template_name += "#tracking-list"

    @debug
    def get_queryset(self) -> QuerySet:
        """
        Returns a queryset of tracking records for the current candidate and tracking week.
        """
        if not self.candidate or self.candidate.cycle.id != self.cycle.id:
            return self.model.objects.none()

        queryset = super().get_queryset()
        queryset = queryset.filter(
            candidate__id=self.candidate.id,
            tracking_date__range=(self.tracking_week.start, self.tracking_week.end),
        )
        queryset = queryset.order_by("tracking_date")
        queryset = queryset.select_related("candidate").all()
        return queryset

    @debug
    def get_context_data(self, **kwargs):
        today = datetime.now(ZoneInfo("America/New_York")).date()
        tracking_data = defaultdict(list)
        tracking_statistics = TrackingStatistics(self.candidate, self.tracking_week)
        cycle_statistics = TrackingStatistics(self.candidate, None)
        cycle_candidates = (
            Candidate.objects.select_related("cycle", "user")
            .filter(cycle=self.cycle)
            .order_by("user__last_name", "user__first_name")
            .all()
        )

        # Transpose rows and columns...
        # [{"a":"x"}, {"a":"y"}, {"a":"z"}] -> {"a":["x", "y", "z"]}
        for tracking in self.object_list.values(
            "id",
            "tracking_date",
            *[
                k
                for k in Requirements.TRACKING_NAMES()
                if getattr(self.cycle.requirements, k, None)
            ],
        ):
            for k, v in tracking.items():
                tracking_data[k].append(v)

        if self.candidate:
            journals_list = (
                JournalPost.objects.filter(
                    created_by=self.candidate.user_id,
                    created__date__range=(
                        self.tracking_week.start,
                        self.tracking_week.end,
                    ),
                )
                .annotate(tracking_date=TruncDate("created"))
                .values_list("tracking_date")
                .annotate(entries=Count("id"))
                .order_by("tracking_date")
                .all()
            )
        else:
            journals_list = JournalPost.objects.none()
        logger.debug(f"Journals {journals_list}")

        # Backfill any missing tracking records for the week with 0s...
        for _date_idx, _date in enumerate(self.tracking_week.dates):
            entries = next((e[1] for e in journals_list if e[0] == _date), 0)
            # If tracking record is missing, backfill with all zeroes...
            if _date not in tracking_data.get("tracking_date", []):
                tracking_data["id"].insert(_date_idx, 0)
                tracking_data["tracking_date"].insert(_date_idx, _date)
                for k in Requirements.TRACKING_NAMES():
                    if getattr(self.cycle.requirements, k, None):
                        tracking_data[k].insert(_date_idx, 0)
            # Backfill journal entries for all records...
            tracking_data["journals"][_date_idx] = entries
        logger.debug("Backfilled: %s", tracking_data)

        context = super().get_context_data(**kwargs)
        context.update(
            TRACKING_NAMES={
                k: v
                for k, v in Requirements.TRACKING_NAMES().items()
                if getattr(self.cycle.requirements, k, None)
            },
            cycle=self.cycle,
            candidate=self.candidate,
            tracking_week=self.tracking_week,
            tracking_data=tracking_data,
            tracking_stats=tracking_statistics.statistics,
            tracking_totals=tracking_statistics.totals,
            cycle_stats=cycle_statistics.statistics,
            cycle_totals=cycle_statistics.totals,
            cycle_start=self.cycle.cycle_pre_start or self.cycle.cycle_start,
            cycle_end=self.cycle.cycle_post_end or self.cycle.cycle_end,
            editable_start=today - timedelta(days=3),
            editable_end=today + timedelta(days=3),
            today=today,
        )

        return context

    # def render_to_response(self, context, **response_kwargs):
    #    response = super().render_to_response(context, **response_kwargs)
    #    return trigger_client_event(response, "trackingListUpdated")


class TrackingAddView(TrackingBaseView, CreateView):
    template_name = "ktbtracker/tracking_form.html"
    form_class = TrackingForm
    model = Tracking

    @cached_property
    def cycle(self):
        return self.candidate.cycle

    @debug
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs.update(
            {
                "cycle": self.cycle,
                "candidate": self.candidate,
                "tracking_date": self.object.tracking_date
                if self.object
                else self.tracking_date or date.today(),
            }
        )
        return kwargs

    def get_success_url(self):
        return reverse_lazy(
            "ktbtracker:journalpost-edit", kwargs={"pk": self.object.pk}
        )

    @debug
    def get_context_data(self, **kwargs):
        tracking_date = (
            self.object.tracking_date
            if self.object
            else self.tracking_date or date.today()
        )
        tracking_day = self.cycle.cycle_day(tracking_date)

        context = super().get_context_data(**kwargs)
        context.update(
            TRACKING_NAMES=Requirements.TRACKING_NAMES(),
            cycle=self.cycle,
            candidate=self.candidate,
            cycle_start=self.cycle.cycle_pre_start or self.cycle.cycle_start,
            cycle_end=self.cycle.cycle_post_end or self.cycle.cycle_end,
            tracking=self.get_initial(),
            tracking_day=tracking_day if tracking_day > 0 else tracking_day - 1,
            tracking_date=tracking_date,
        )

        return context

    @debug
    def form_valid(self, form: TrackingForm) -> HttpResponse:
        self.object = form.save(commit=False)
        return render(self.request, self.template_name, {"object": self.object})


class TrackingEditView(TrackingBaseView, UpdateView):
    template_name = "ktbtracker/tracking_form.html"
    form_class = TrackingForm
    model = Tracking

    @cached_property
    def candidate(self) -> Candidate:
        return self.get_object().candidate

    @cached_property
    def cycle(self):
        return self.candidate.cycle

    @debug
    def get_queryset(self) -> QuerySet:
        return super().get_queryset()

    @debug
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs.update(
            {
                "cycle": self.cycle,
                "candidate": self.candidate,
                "tracking_date": self.object.tracking_date
                if self.object
                else date.today(),
            }
        )

        return kwargs

    @debug
    def get_context_data(self, **kwargs):
        tracking_date = self.object.tracking_date if self.object else date.today()
        tracking_day = self.cycle.cycle_day(tracking_date)

        context = super().get_context_data(**kwargs)
        context.update(
            TRACKING_NAMES=Requirements.TRACKING_NAMES(),
            cycle=self.cycle,
            candidate=self.candidate,
            cycle_start=self.cycle.cycle_pre_start or self.cycle.cycle_start,
            cycle_end=self.cycle.cycle_post_end or self.cycle.cycle_end,
            tracking=self.get_initial(),
            tracking_day=tracking_day if tracking_day > 0 else tracking_day - 1,
            tracking_date=tracking_date,
        )

        return context

    def get_success_url(self):
        return reverse_lazy("ktbtracker:tracking-list", fragment="tracking-list")

    @debug
    def form_valid(self, form):
        self.object = form.save()
        if self.request.htmx:
            response = HttpResponseClientRefresh()  # HttpResponseClientRefresh()
            return trigger_client_event(response, "closeEditor")

        return super().form_valid(form)

    @debug
    def form_invalid(self, form):
        logger.debug(f"form invalid: {form.errors=}")
        response = super().form_invalid(form)


class TrackingFormView(TrackingBaseView, FormView):
    template_name = "ktbtracker/tracking_form.html"
    form_class = TrackingForm

    @debug
    def get_initial(self):
        tracking_date: date = self.kwargs.get("tracking_date")
        try:
            tracking = Tracking.objects.select_related("candidate").get(
                candidate=self._candidate, tracking_date=tracking_date
            )
        except Tracking.DoesNotExist:
            tracking = Tracking(candidate=self._candidate, tracking_date=tracking_date)

        return model_to_dict(tracking)

    @debug
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            TRACKING_NAMES=Requirements.TRACKING_NAMES,
            cycle=self._cycle,
            candidate=self._candidate,
            cycle_day=self._cycle.cycle_day(self.kwargs.get("tracking_date")),
            tracking=self.get_initial(),
        )

        return context

    @debug
    def get_form_kwargs(self):
        # Add additional keywords to initialize the ModelForm
        kwargs = super(TrackingFormView, self).get_form_kwargs()
        kwargs.update(cycle=self._cycle)

        return kwargs

    @debug
    def form_valid(self, form: TrackingForm):
        logger.info(f"TrackingForm.form_valid({form.fields})")
        return render(
            self.request, "tracking/partials/tracking.html", self.get_context_data()
        )
