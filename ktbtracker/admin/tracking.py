from django.contrib import admin

from ktbtracker.models import Tracking, Requirements


@admin.register(Tracking)
class TrackingAdmin(admin.ModelAdmin):
    # Columns to display in the list view
    list_display = (
        "tracking_date",
        "candidate__cycle__title",
        "candidate__user",
        "id",
    )

    def get_readonly_fields(self, request, obj: Tracking | None = None) -> tuple[str, ...] | list[str]:
        if obj:
            return (("created", "created_by", "modified", "modified_by") +
                    tuple(k for k in Requirements.TRACKING_NAMES() if getattr(obj.candidate.cycle.requirements, k, 0) == 0))
        return ("created", "created_by", "modified", "modified_by")
