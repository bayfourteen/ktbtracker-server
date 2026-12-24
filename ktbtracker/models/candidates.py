from django.db import models
from django.utils.translation import gettext_lazy as _

from config import settings

from .cycles import Cycle
from .journals import JournalPost


class Candidate(models.Model):
    class Meta:
        verbose_name = _("Candidate")
        verbose_name_plural = _("Candidates")
        unique_together = (("user", "cycle"),)

    class Status(models.IntegerChoices):
        INACTIVE = 0, _("Inactive")
        ACTIVE = 1, _("Active")
        GRADUATE = 2, _("Graduate")
        DNF = -2, _("Did Not Finish")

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

    poom = models.BooleanField(default=False)  # This field type is a guess.
    audit = models.BooleanField(default=False)  # This field type is a guess.
    hidden = models.BooleanField(default=False)  # This field type is a guess.
    status = models.IntegerField(default=0, choices=Status)
    belt_rank = models.IntegerField(default=0, choices=BeltRank)
    cycle_cont = models.IntegerField(default=0, blank=True)
    essays = models.IntegerField(default=0, blank=True)
    letters = models.IntegerField(default=0, blank=True)
    # -- Exam Results --
    exam_burpees = models.IntegerField(default=0, blank=True, verbose_name=_("burpees"))
    exam_planks = models.IntegerField(default=0, blank=True, verbose_name=_("planks"))
    exam_pull_ups = models.IntegerField(default=0, blank=True, verbose_name=_("pull_ups"))
    exam_push_ups = models.IntegerField(default=0, blank=True, verbose_name=_("push_ups"))
    exam_run = models.FloatField(default=0, blank=True, verbose_name=_("miles"))
    exam_sit_ups = models.IntegerField(default=0, blank=True, verbose_name=_("sit_ups"))
    exam_written = models.FloatField(default=0, blank=True, verbose_name=_("written"))
    # -- Pre-Exam Results --
    pre_exam_burpees = models.IntegerField(default=0, blank=True, verbose_name=_("burpees"))
    pre_exam_planks = models.IntegerField(default=0, blank=True, verbose_name=_("planks"))
    pre_exam_pull_ups = models.IntegerField(default=0, blank=True, verbose_name=_("pull_ups"))
    pre_exam_push_ups = models.IntegerField(default=0, blank=True, verbose_name=_("push_ups"))
    pre_exam_run = models.FloatField(default=0, blank=True, verbose_name=_("miles"))
    pre_exam_sit_ups = models.IntegerField(default=0, blank=True, verbose_name=_("sit_ups"))
    pre_exam_written = models.FloatField(default=0, blank=True, verbose_name=_("written"))
    # -- Metadata --
    created = models.DateTimeField(auto_now_add=True)
    created_by = models.IntegerField(default=0)
    modified = models.DateTimeField(auto_now=True)
    modified_by = models.IntegerField(default=0)
    # -- ORM Relationships --
    # tracking = models.ManyToManyField(Tracking, through="Tracking", related_name="candidates")
    cycle = models.ForeignKey(Cycle, models.DO_NOTHING, related_name="candidates", verbose_name=_("Cycle"))
    user = models.ForeignKey(settings.AUTH_USER_MODEL, models.DO_NOTHING, related_name="candidates", verbose_name=_("User"))

    @property
    def get_audit_display(self) -> str:
        return '<i class="text-success bi bi-check-circle-fill"></i>' if self.audit else '-'

    @property
    def get_candidate_name(self) -> str:
        return f"{self.user.first_name.capitalize() + ' ' if self.user.first_name else ''}"\
               f"{self.user.last_name.capitalize() + ' ' if self.user.last_name else ''}"\
               f"({self.user.username})"

    @property
    def get_hidden_display(self) -> str:
        return '<i class="text-{} bi bi-{}"></i>'.format(
            "danger" if self.hidden else "success",
            "x-circle-fill" if self.hidden else "check-circle-fill")
        #return "-" if self.hidden else '<i class="text-success bi bi-check-circle-fill"></i>'

    @property
    def get_last_journaled_display(self) -> str:
        return (JournalPost.objects.filter(created_by=self.user_id)
                .order_by("-created")
                .first().created.strftime("%Y-%m-%d")) \
            if JournalPost.objects.filter(created_by=self.user_id).exists() else "-"

    @property
    def get_last_tracked_display(self) -> str:
        return self.tracking.filter(candidate=self).first().created.strftime("%Y-%m-%d") \
            if self.tracking.filter(candidate=self).exists() else "-"

    @property
    def get_poom_display(self) -> str:
        return '<i class="text-success bi bi-check-circle-fill"></i>' if self.poom else '-'

    def __str__(self):
        return f"{self.user} ({self.id:,})"
