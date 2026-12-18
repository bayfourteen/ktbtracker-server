from dataclasses import dataclass
from enum import Enum
from typing import Any

from django.db import models
from django.utils.translation import gettext_lazy as _
from django_stubs_ext import StrPromise


class classproperty:
    def __init__(self, f):
        self.f = f

    def __get__(self, instance, owner):
        return self.f(owner)


@dataclass
class RequirementsConfig:
    title: StrPromise
    description: StrPromise


class Requirements(Enum):
    JOURNALS = RequirementsConfig(
        _("journals"),
        _("dream_team")
    )
    # --- Physical Requirements ---
    BURPEES = RequirementsConfig(
        _("burpees"),
        _("dream_team")
    )
    JUMPS = RequirementsConfig(
        _("jumps"),
        _("dream_team")
    )
    KICKS = RequirementsConfig(
        _("kicks"),
        _("dream_team")
    )
    MILES = RequirementsConfig(
        _("miles"),
        _("dream_team")
    )
    PLANKS = RequirementsConfig(
        _("planks"),
        _("dream_team")
    )
    POOMSAE = RequirementsConfig(
        _("poomsae"),
        _("dream_team")
    )
    PULL_UPS = RequirementsConfig(
        _("pull_ups")   ,
        _("dream_team")
    )
    PUSH_UPS = RequirementsConfig(
        _("push_ups"),
        _("dream_team")
    )
    ROLLS_FALLS = RequirementsConfig(
        _("rolls_falls"),
        _("dream_team")
    )
    SELF_DEFENSE = RequirementsConfig(
        _("self_defense"),
        _("dream_team")
    )
    SIT_UPS = RequirementsConfig(
        _("sit_ups"),
        _("dream_team")
    )
    SPARRING = RequirementsConfig(
        _("sparring"),
        _("dream_team")
    )
    # --- Class Requirements ---
    CLASS_DREAM_TEAM = RequirementsConfig(
        _("class_dream_team"),
        _("dream_team")
    )
    CLASS_HYPER_PRO = RequirementsConfig(
        _("class_hyper_pro"),
        _("dream_team")
    )
    CLASS_MASTER_Q = RequirementsConfig(
        _("class_master_q"),
        _("dream_team")
    )
    CLASS_PMAA = RequirementsConfig(
        _("class_pmaa"),
        _("dream_team")
    )
    CLASS_SATURDAY = RequirementsConfig(
        _("class_saturday"),
        _("dream_team")
    )
    CLASS_SPARRING = RequirementsConfig(
        _("class_sparring"),
        _("dream_team")
    )
    CLASS_WEEKDAY = RequirementsConfig(
        _("class_weekday"),
        _("dream_team")
    )
    # --- Other Requirements ---
    LEADERSHIP = RequirementsConfig(
        _("Leadership"),
        _("dream_team")
    )
    LEADERSHIP2 = RequirementsConfig(
        _("leadership2"),
        _("dream_team")
    )
    MEDITATION = RequirementsConfig(
        _("meditation"),
        _("dream_team")
    )
    MENTEE = RequirementsConfig(
        _("mentee"),
        _("dream_team")
    )
    MENTOR = RequirementsConfig(
        _("mentor"),
        _("dream_team")
    )
    RAOK = RequirementsConfig(
        _("raok"),
        _("dream_team")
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



PREFIXES = ["mr", "mrs", "ms", "miss", "dr", "hon", "mayor", "president", "pres", "master", "grandmaster"]
SUFFIXES = ["jr", "sr", "iii", "iv", "phd", "md", "dds", "od", "ret"]


class FormatStyle(Enum):
    SHORT = "short"
    MEDIUM = "medium"
    LONG = "long"
    ABBREVIATED = "abbrev"
    SORTED = "sorted"


@dataclass
class PersonNameComponents:
    _person_name: str

    name_prefix: str | None
    given_name: str | None
    middle_name: str | None
    family_name: str | None
    name_suffix: str | None
    nickname: str | None
    phonetic_representation: str | None

    def __init__(self, person_name: str, **kwargs: Any):
        super().__init__(**kwargs)
        self._person_name = person_name or ""

        components = person_name.replace(",", "").split()

        #
        # If there are 3 or more components, the name _may_ have a prefix and/or suffix...
        #
        if len(components) > 2:
            # If the first component matches a known prefix, extract it and remove it
            if len(components) > 1 and components[0].replace(".", "").lower() in PREFIXES:
                self.name_prefix = components[0]
                components = components[1:]
            else:
                self.name_prefix = None

            # IF the last component matches a known suffix, extract it and remove it
            if len(components) > 1 and components[-1].replace(".", "").lower() in SUFFIXES:
                self.name_suffix = components[-1]
                components = components[:-1]
            else:
                self.name_suffix = None
        else:
            self.name_prefix = None
            self.name_suffix = None

        if len(components) > 2:
            self.given_name = components[0]
            self.family_name = components[-1]
            self.middle_name = " ".join(components[1:-1])
        elif len(components) > 1:
            self.given_name = components[0]
            self.family_name = components[-1]
            self.middle_name = None
        else:
            self.given_name = components[0]
            self.family_name = None
            self.middle_name = None

    @property
    def full_name(self) -> str:
        return self.formatted(FormatStyle.LONG)

    @property
    def initials(self) -> str:
        return self.formatted(FormatStyle.ABBREVIATED)

    def formatted(self, style: FormatStyle = FormatStyle.LONG) -> str:
        match style:
            case FormatStyle.SHORT:
                return f"{self.given_name.title()}".strip() if self.given_name else ""
            case FormatStyle.MEDIUM:
                return "".join(
                    [
                        f"{self.given_name.title()}" if self.given_name else "",
                        f" {self.family_name.title()[0]}." if self.family_name else "",
                     ]
                ).strip()
            case FormatStyle.LONG:
                return "".join(
                    [
                        f"{self.name_prefix.title()}" if self.name_prefix else "",
                        f" {self.given_name.title()}" if self.given_name else "",
                        f" {self.middle_name.title()}" if self.middle_name else "",
                        f" {self.family_name.title()}" if self.family_name else "",
                        f" {self.name_suffix.title()}" if self.name_suffix else "",
                    ]
                ).strip()
            case FormatStyle.ABBREVIATED:
                return "".join(
                    [
                        (self.given_name or "")[0],
                        (self.middle_name or "")[0],
                        (self.family_name or "")[0],
                    ]
                ).strip()
            case FormatStyle.SORTED:
                sorted_name = "".join(
                    [
                        f"{self.family_name}" if self.family_name else "",
                        f" {self.name_suffix}," if self.name_suffix else ",",
                        f" {self.name_prefix}" if self.name_prefix else "",
                        f" {self.given_name}" if self.given_name else "",
                        f" {self.middle_name}" if self.middle_name else "",
                    ]
                ).strip()
                return "" if sorted_name == "," else sorted_name[2:] if sorted_name.startswith(",") else sorted_name

    def __str__(self) -> str:
        return "PersonNameComponents("\
               f"_person_name={self._person_name}"\
               f", name_prefix={self.name_prefix}"\
               f", given_name={self.given_name}"\
               f", middle_name={self.middle_name}"\
               f", family_name={self.family_name}"\
               f", name_suffix={self.name_suffix}"\
               ")"

    def __repr__(self) -> str:
        return f"PersonNameComponents('{self._person_name}')"


class BeltRank(models.IntegerChoices):
    BOCHO_DAN = 0, _("Bocho Dan")
    FIRST_DAN = 1, _("First Dan")
    SECOND_DAN = 2, _("Second Dan")
    THIRD_DAN = 3, _("Third Dan")
    FOURTH_DAN = 4, _("Fourth Dan")
    FIFTH_DAN = 5, _("Fifth Dan")
    SIXTH_DAN = 6, _("Sixth Dan")
    SEVENTH_DAN = 7, _("Seventh Dan")
    EIGHTH_DAN = 8, _("Eighth Dan")
    NINTH_DAN = 9, _("Ninth Dan")


class Status(models.IntegerChoices):
    INACTIVE = 0, _("Inactive")
    ACTIVE = 1, _("Active")
    GRADUATE = 2, _("Graduate")
    DNF = -2, _("Did Not Finish")
