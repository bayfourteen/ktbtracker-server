from django.contrib import admin
from django.contrib.auth.models import AbstractUser
from django.utils.html import format_html
from django.utils.safestring import SafeString
from django.utils.translation import gettext as _

from ktbtracker.models import Candidate, Cycle, CycleChoiceField, User, UserChoiceField
from ktbtracker.utils import true_false_display


@admin.register(Candidate)
class CandidatesAdmin(admin.ModelAdmin):
    # Columns to display in the list view
    list_display = (
        "candidate_name",
        "cycle_title",
        "rank",
        "status",
        "audit_icon",
        "user__email",
        "id",
    )

    # Clickable links that open the detail view
    list_display_links = ("id",)

    # Fields that can be filtered via a right-hand sidebar
    list_filter = ()

    # Columns searchable via a top search bar
    search_fields = ("name", "description")

    # Fields that can be edited directly on the list view page
    list_editable = ()

    # Sets the default order of items (- means descending)
    ordering = ("user__last_name", "-user__first_name", "-cycle_id")

    # Pagination: number of items per page
    list_per_page = 25

    list_select_related = ("user", "cycle")

    readonly_fields = ("created", "created_by", "modified", "modified_by")

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "cycle":
            return CycleChoiceField(Cycle.objects.order_by("-cycle_start").all())
        if db_field.name == "user":
            return UserChoiceField(
                User.objects.order_by("last_name", "first_name", "username").all()
            )

        return super().formfield_for_foreignkey(db_field, request, **kwargs)

    @admin.display(description=_("Audit"), boolean=False)
    def audit_icon(self, obj: Candidate) -> SafeString | str:
        if obj.audit:
            return format_html('<i class="text-success fa-solid fa-circle-check"></i>', obj.audit)
        return "-"

    @admin.display(empty_value="N/A", description=_("Name"))
    def candidate_name(self, obj) -> str:
        return f"{obj.user.last_name + ', ' if obj.user.last_name else ''}{obj.user.first_name} ({obj.user.username})"

    @admin.display(empty_value="N/A", description="Cycle | Split Cycle")
    def cycle_title(self, obj) -> str:
        if obj.cycle_cont:
            split_cycle = Cycle.objects.get(id=obj.cycle_cont)
            return f"{obj.cycle.title} | {split_cycle.title}"
        return obj.cycle.title if obj.cycle else "N/A"

    @admin.display(empty_value="N/A", description=_("Rank"))
    def rank(self, obj) -> str:
        return Candidate.BeltRank(obj.belt_rank).label
