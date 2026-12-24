import dataclasses
from collections import OrderedDict
from dataclasses import dataclass
from datetime import timedelta

from django.db import models
from django.db.models.functions import TruncDate
from django.utils.translation import gettext_lazy as _

from ..utils import debug
from .candidates import Candidate
from .cycles import CycleWeek
from .journals import JournalPost
from .requirementsets import Requirements

TRACKING_NAMES = OrderedDict({e.key: e.title for e in Requirements})


class Tracking(models.Model):
    class Meta:
        verbose_name = _("Tracking")
        verbose_name_plural = _("Tracking")
        unique_together = (('tracking_date', 'candidate'),)

    tracking_date = models.DateField()
    # -- Requirements --
    burpees = models.IntegerField(default=0)
    class_dream_team = models.IntegerField(default=0, blank=True, verbose_name=_("class_dream_team"))
    class_hyper_pro = models.IntegerField(default=0, blank=True, verbose_name=_("class_hyper_pro"))
    class_master_q = models.IntegerField(default=0, blank=True, verbose_name=_("class_master_q"))
    class_pmaa = models.IntegerField(default=0, blank=True, verbose_name=_("class_pmaa"))
    class_saturday = models.IntegerField(default=0, blank=True, verbose_name=_("class_saturday"))
    class_sparring = models.IntegerField(default=0, blank=True, verbose_name=_("class_sparring"))
    class_weekday = models.IntegerField(default=0, blank=True, verbose_name=_("class_weekday"))
    journals = models.IntegerField(default=0, blank=True, verbose_name=_("journals"))
    jumps = models.FloatField(default=0, blank=True, verbose_name=_("jumps"))
    kicks = models.IntegerField(default=0, blank=True, verbose_name=_("kicks"))
    leadership = models.IntegerField(default=0, blank=True, verbose_name=_("leadership"))
    leadership2 = models.IntegerField(default=0, blank=True, verbose_name=_("leadership2"))
    meditation = models.FloatField(default=0, blank=True, verbose_name=_("meditation"))
    mentee = models.IntegerField(default=0, blank=True, verbose_name=_("mentee"))
    mentor = models.IntegerField(default=0, blank=True, verbose_name=_("mentor"))
    miles = models.FloatField(default=0, blank=True, verbose_name=_("miles"))
    planks = models.IntegerField(default=0, blank=True, verbose_name=_("planks"))
    poomsae = models.IntegerField(default=0, blank=True, verbose_name=_("poomsae"))
    pull_ups = models.IntegerField(default=0, blank=True, verbose_name=_("pull_ups"))
    push_ups = models.IntegerField(default=0, blank=True, verbose_name=_("push_ups"))
    raok = models.IntegerField(default=0, blank=True, verbose_name=_("raok"))
    rolls_falls = models.IntegerField(default=0, blank=True, verbose_name=_("rolls_falls"))
    self_defense = models.IntegerField(default=0, blank=True, verbose_name=_("self_defense"))
    sit_ups = models.IntegerField(default=0, blank=True, verbose_name=_("sit_ups"))
    sparring = models.FloatField(default=0, blank=True, verbose_name=_("sparring"))
    # -- Metadata --
    created = models.DateTimeField(auto_now_add=True)
    created_by = models.IntegerField(default=0)
    modified = models.DateTimeField(auto_now=True)
    modified_by = models.IntegerField(default=0)
    # -- ORM Relationships --
    candidate = models.ForeignKey(Candidate, models.DO_NOTHING, related_name="tracking")


# Create your models here.
@dataclass
class TrackingFields:
    burpees: float = 0.0
    class_dream_team: float = 0.0
    class_hyper_pro: float = 0.0
    class_master_q: float = 0.0
    class_pmaa: float = 0.0
    class_saturday: float = 0.0
    class_sparring: float = 0.0
    class_weekday: float = 0.0
    journals: float = 0.0
    jumps: float = 0.0
    kicks: float = 0.0
    leadership: float = 0.0
    leadership2: float = 0.0
    meditation: float = 0.0
    mentee: float = 0.0
    mentor: float = 0.0
    miles: float = 0.0
    planks: float = 0.0
    poomsae: float = 0.0
    pull_ups: float = 0.0
    push_ups: float = 0.0
    raok: float = 0.0
    rolls_falls: float = 0.0
    self_defense: float = 0.0
    sit_ups: float = 0.0
    sparring: float = 0.0


@dataclass
class TrackingStatistics:
    candidate: 'Candidate | None'
    cycle_week: CycleWeek | None = None
    overall: float = 0.0
    totals: TrackingFields = dataclasses.field(default_factory=TrackingFields)
    statistics: TrackingFields = dataclasses.field(default_factory=TrackingFields)

    def __post_init__(self):
        self.calculate()

    @debug
    def calculate(self):
        if not self.candidate:
            return
  # noqa: F821
        eligible_names = [e for e in TRACKING_NAMES if getattr(self.candidate.cycle.requirements, e, 0) > 0]
        start_date = self.cycle_week.start if self.cycle_week else self.candidate.cycle.cycle_start
        end_date = self.cycle_week.end if self.cycle_week else self.candidate.cycle.cycle_end
        candidate_tracking = (
            Tracking.objects.select_related("candidate")
            .filter(
                candidate__id=self.candidate.id or 0,
                tracking_date__range=(start_date, end_date + timedelta(days=1))
            )
        )
        journals_total = (
            JournalPost.objects.filter(
                created_by=self.candidate.user_id,
                created__date__range=(start_date, end_date + timedelta(days=1))
            )
            .annotate(tracking_date=TruncDate("created"))
            .values("tracking_date")
            .distinct()
            .count()
        )

        # Calculate the multiplication factor between 0.0 and 1.0 based on the date range of the statistics
        factor = min(max((((end_date - start_date).days + 1) / self.candidate.cycle.cycle_days), 0.0), 1.0)

        for name in eligible_names:
            setattr(self.totals, name, sum([getattr(t, name, 0) for t in list(candidate_tracking)]))
            if factor > 0.0:
                setattr(self.statistics, name, getattr(self.totals, name, 0) / (getattr(self.candidate.cycle.requirements, name) * factor))
            else:
                setattr(self.statistics, name, 0)

        # Handle journals separately (to avoid complicated SQL)
        self.totals.journals = journals_total
        self.statistics.journals = journals_total / (50 * factor)

        self.overall = sum([getattr(self.statistics, name, 0) for name in eligible_names]) / len(eligible_names) \
            if len(eligible_names) > 0 else 0.0


@dataclass
class TrackingFullStatistics:
    candidate: Candidate
    overall: float = 0.0
    cycle: TrackingStatistics = None
    weeks: list[TrackingStatistics] = dataclasses.field(default_factory=list)

    def __post_init__(self):
        self.calculate()

    @debug
    def calculate(self):
        if not self.candidate:
            return

        for cycle_week in range(self.candidate.cycle.cycle_weeks):
            self.weeks.append(TrackingStatistics(candidate=self.candidate, cycle_week=self.candidate.cycle.cycle_week(cycle_week)))

        self.cycle = TrackingStatistics(candidate=self.candidate)

        self.overall = sum(w.overall for w in self.weeks) / len(self.weeks) if self.weeks else 0.0
