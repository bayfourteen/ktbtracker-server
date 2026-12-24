from dataclasses import dataclass
from datetime import date, timedelta

from django.db import models
from django.forms.models import ModelChoiceField
from django.utils.translation import gettext_lazy as _

from ktbtracker.models.requirementsets import RequirementSet


@dataclass
class CycleWeek:
    week: int
    start: date

    @property
    def days(self) -> list[int]:
        return list(range((self.week * 7), ((self.week * 7) + 7)))

    @property
    def dates(self) -> list[date]:
        return [self.start + timedelta(days=n) for n in range(0, 7)]

    @property
    def end(self) -> date | None:
        return self.start + timedelta(days=6)


class Cycle(models.Model):
    class Meta:
        verbose_name = _("Cycle")
        verbose_name_plural = _("Cycles")

    title = models.CharField(max_length=255)
    alias = models.CharField(unique=True, max_length=255)
    cycle_end = models.DateField()
    cycle_post_end = models.DateField(blank=True, null=True)
    cycle_pre_start = models.DateField(blank=True, null=True)
    cycle_start = models.DateField()
    cycle_week_start = models.IntegerField()
    # -- Requirements --
    burpees = models.IntegerField(default=0, blank=True, verbose_name=_("burpees"))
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
    requirements = models.ForeignKey(RequirementSet, models.DO_NOTHING, related_name="cycles")

    @property
    def cycle_days(self) -> int:
        return (self.cycle_end - self.cycle_start).days + 1

    @property
    def cycle_weeks(self) -> int:
        return int(self.cycle_days / 7)

    @property
    def cycle_title(self) -> str:
        return _("Fall %(year)s") % {"year": self.cycle_year} if "Fall" in self.title \
            else _("Spring %(year)s") % {"year": self.cycle_year}

    @property
    def cycle_season(self) -> str:
        return self.title.strip().split()[0]

    @property
    def cycle_year(self) -> str:
        return self.title.strip().split()[1]

    def cycle_day(self, cycle_date: date | None = None) -> int:
        return ((cycle_date or date.today()) - self.cycle_start).days + 1

    def cycle_week(self, week: int = 0) -> CycleWeek:
        return CycleWeek(week=week, start=self.cycle_start + timedelta(days=week * 7))

    def cycle_week_of(self, cycle_date: date | None = None) -> CycleWeek:
        return self.cycle_week(((cycle_date or date.today()) - self.cycle_start).days // 7)

    def __str__(self):
        return self.cycle_title


class CycleChoiceField(ModelChoiceField):
    def label_from_instance(self, obj: Cycle):
        return f"{obj.title}"
