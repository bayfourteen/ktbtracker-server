from dataclasses import dataclass
from enum import Enum

from django.db import models
from django.utils.translation import gettext_lazy as _
from django_stubs_ext import StrPromise


@dataclass
class RequirementsConfig:
    title: StrPromise
    description: StrPromise


class Requirements(Enum):
    JOURNALS = RequirementsConfig(
        _("journals"),
        _("journsls_desc")
    )
    # --- Physical Requirements ---
    BURPEES = RequirementsConfig(
        _("burpees"),
        _("burpees_desc")
    )
    JUMPS = RequirementsConfig(
        _("jumps"),
        _("jumps_desc")
    )
    KICKS = RequirementsConfig(
        _("kicks"),
        _("kicks_desc")
    )
    MILES = RequirementsConfig(
        _("miles"),
        _("miles_desc")
    )
    PLANKS = RequirementsConfig(
        _("planks"),
        _("planks_desc")
    )
    POOMSAE = RequirementsConfig(
        _("poomsae"),
        _("poomsae_desc")
    )
    PULL_UPS = RequirementsConfig(
        _("pull_ups")   ,
        _("pull_ups_desc")
    )
    PUSH_UPS = RequirementsConfig(
        _("push_ups"),
        _("push_ups_desc")
    )
    ROLLS_FALLS = RequirementsConfig(
        _("rolls_falls"),
        _("rolls_falls_desc")
    )
    SELF_DEFENSE = RequirementsConfig(
        _("self_defense"),
        _("self_defense_desc")
    )
    SIT_UPS = RequirementsConfig(
        _("sit_ups"),
        _("sit_ups_desc")
    )
    SPARRING = RequirementsConfig(
        _("sparring"),
        _("sparring_desc")
    )
    # --- Class Requirements ---
    CLASS_DREAM_TEAM = RequirementsConfig(
        _("class_dream_team"),
        _("class_dream_team_desc")
    )
    CLASS_HYPER_PRO = RequirementsConfig(
        _("class_hyper_pro"),
        _("class_hyper_pro_desc")
    )
    CLASS_MASTER_Q = RequirementsConfig(
        _("class_master_q"),
        _("class_master_q_desc")
    )
    CLASS_PMAA = RequirementsConfig(
        _("class_pmaa"),
        _("class_pmaa_desc")
    )
    CLASS_SATURDAY = RequirementsConfig(
        _("class_saturday"),
        _("class_saturday_desc")
    )
    CLASS_SPARRING = RequirementsConfig(
        _("class_sparring"),
        _("class_sparring_desc")
    )
    CLASS_WEEKDAY = RequirementsConfig(
        _("class_weekday"),
        _("class_weekday_desc")
    )
    # --- Other Requirements ---
    LEADERSHIP = RequirementsConfig(
        _("Leadership"),
        _("leadership_desc")
    )
    LEADERSHIP2 = RequirementsConfig(
        _("leadership2"),
        _("leadership2_desc")
    )
    MEDITATION = RequirementsConfig(
        _("meditation"),
        _("meditation_desc")
    )
    MENTEE = RequirementsConfig(
        _("mentee"),
        _("mentee_desc")
    )
    MENTOR = RequirementsConfig(
        _("mentor"),
        _("mentor_desc")
    )
    RAOK = RequirementsConfig(
        _("raok"),
        _("raok_desc")
    )

    @classmethod
    def get_description(cls, key: str, default: str | None = None, case_sensitive: bool = False):
        if key is None:
            return default
        if case_sensitive:
            for m in cls:
                if m.name == key:
                    return m.value.description
            return default
        target = str(key).lower()
        for m in cls:
            if m.name.lower() == target:
                return m.value.description
        return default

    @property
    def description(self) -> str:
        return str(self.value.description)

    @property
    def key(self) -> str:
        return self.name.lower()

    @property
    def title(self) -> str:
        return str(self.value.title)

    @classmethod
    def get_title(cls, key: str, default: str | None = None, case_sensitive: bool = False):
        if key is None:
            return default
        if case_sensitive:
            for m in cls:
                if m.name == key:
                    return m.value.title
            return default
        target = str(key).lower()
        for m in cls:
            if m.name.lower() == target:
                return m.value.title
        return default

    @classmethod
    def TRACKING_NAMES(cls) -> dict[str, str]:
        return {e.key: e.title for e in cls}

    @classmethod
    def CLASS(cls):
        return [
            Requirements.CLASS_DREAM_TEAM,
            Requirements.CLASS_HYPER_PRO,
            Requirements.CLASS_MASTER_Q,
            Requirements.CLASS_SATURDAY,
            Requirements.CLASS_SPARRING,
            Requirements.CLASS_WEEKDAY,
        ]

    @classmethod
    def OTHER(cls):
        return [
            Requirements.JOURNALS,
            Requirements.LEADERSHIP,
            Requirements.LEADERSHIP2,
            Requirements.MEDITATION,
            Requirements.MENTEE,
            Requirements.MENTOR,
            Requirements.RAOK,
        ]

    @classmethod
    def PHYSICAL(cls):  # noqa: F821
        return [
            Requirements.BURPEES,
            Requirements.JUMPS,
            Requirements.KICKS,
            Requirements.MILES,
            Requirements.PLANKS,
            Requirements.POOMSAE,
            Requirements.PULL_UPS,
            Requirements.PUSH_UPS,
            Requirements.ROLLS_FALLS,
            Requirements.SELF_DEFENSE,
            Requirements.SIT_UPS,
            Requirements.SPARRING,
        ]


class RequirementSet(models.Model):
    """
    Represents a set of requirements for a specific belt rank and cycle.
    """
    class Meta:
        verbose_name = _("Requirement Set")
        verbose_name_plural = _("Requirement Sets")

    title = models.CharField(max_length=255)
    alias = models.CharField(unique=True, max_length=255)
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
    # cycles = models.ForeignKey(Cycle, models.DO_NOTHING, related_name="requirements", verbose_name=_("Cycle"))

