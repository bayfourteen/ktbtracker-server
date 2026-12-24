from crispy_bootstrap5.bootstrap5 import Switch
from crispy_forms.bootstrap import UneditableField
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Div, Field, Fieldset, Hidden, Layout
from django import forms
from django.forms import ChoiceField
from django.utils.translation import gettext as _

from ktbtracker.models import Candidate, Cycle, Requirements
from ktbtracker.utils import info_popover


class CandidateForm(forms.ModelForm):
    poom = forms.BooleanField(required=False, label=info_popover(
        _("Under 13"),
        _("The candidate is a under the age of 13 and may be subject to different requirements and restrictions.")))
    audit = forms.BooleanField(required=False, label=info_popover(
        _("Audit Cycle"),
        _("The candidate is auditing the cycle and will not be required to complete any requirements.")))
    hidden = forms.BooleanField(required=False, label=info_popover(
        _("Hide"),
        _("The candidate will not be displayed in the candidate list and will not be included in any reports.")))
    cycle_cont = ChoiceField(required=False, choices=[], label=info_popover(
        _("Split Cycle (From)"),
        _("A percentage of completed requirements will be carried over from the selected cycle.")))
    status = forms.ChoiceField(required=False, choices=Candidate.Status, label=info_popover(
        _("Status"),
        _("The status of the candidate.")))
    belt_rank = forms.ChoiceField(required=True, choices=Candidate.BeltRank, label=info_popover(
        _("Belt Rank"),
        _("The belt rank of the candidate.")))

    class Meta:
        model = Candidate
        fields = "__all__"
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Update cycle_cont choices to include all cycles except the current one
        self.fields["cycle_cont"].choices = self.get_cycle_choices()

        # Set popover labels for physical requirements (pre-exam and exam)
        for field in Requirements.PHYSICAL():
            if "exam_" + field.key in self.fields:
                self.fields["exam_" + field.key].label = info_popover(field.title, field.description)
            if "pre_exam_" + field.key in self.fields:
                self.fields["pre_exam_" + field.key].label = info_popover(field.title, field.description)

        # --- Crispy Forms ---
        self.helper = FormHelper()
        self.helper.form_tag = False
        self.helper.layout = Layout(
            Hidden("id", self.instance.id),
            Div(
                Div(
                    UneditableField("user", css_class="form-control-lg")
                    if self.instance.id > 0 else "user",
                    css_class="col-md-6 col-sm-12",
                ),
                Div(
                    UneditableField("cycle", css_class="form-control-lg")
                    if self.instance.id > 0 else "cycle",
                    css_class="col-md-6 col-sm-12",
                ),
                css_class="row g-3",
            ),
            Div(
                Div(
                    Fieldset(
                        _("Candidate Status"),
                        Div(
                            "status",
                            css_class="col-md-2 col-sm-12",
                        ),
                        Div(
                            "belt_rank",
                            css_class="col-md-2 col-sm-12",
                        ),
                        Div(
                            Switch("poom", wrapper_class="form-check-reverse"),
                            css_class="col-md-2 col-sm-12",
                        ),
                        Div(
                            Switch("audit", wrapper_class="form-check-reverse"),
                            css_class="col-md-2 col-sm-12",
                        ),
                        Div(
                            Switch("hidden", wrapper_class="form-check-reverse"),
                            css_class="col-md-2 col-sm-12",
                        ),
                        css_class="row g-3",
                    ),
                    css_class="col-md-10 col-sm-12",
                ),
                Fieldset(
                    _("Split Cycle"),
                    Div(
                        "cycle_cont",
                        css_class="col-sm-12",
                    ),
                    css_class="col-md-2 col-sm-12",
                ),
                css_class="row g-3",
            ),
            Div(
                Div(
                    Fieldset(
                        _("Pre-Exam Results"),
                        "pre_exam_burpees",
                        "pre_exam_planks",
                        "pre_exam_pull_ups",
                        "pre_exam_push_ups",
                        "pre_exam_run",
                        "pre_exam_sit_ups",
                        "pre_exam_written",
                    ),
                    css_class="col-md-6 col-sm-12",
                ),
                Div(
                    Fieldset(
                        _("Exam Results"),
                        "exam_burpees",
                        "exam_planks",
                        "exam_pull_ups",
                        "exam_push_ups",
                        "exam_run",
                        "exam_sit_ups",
                        "exam_written",
                    ),
                    css_class="col-md-6 col-sm-12",
                ),
                css_class="row g-3",
            ),
        )

    def get_cycle_choices(self) -> list[tuple[int, str]]:
        return list([(0, "-")] + list(
            Cycle.objects.exclude(id=self.instance.cycle.id).order_by("-cycle_start").values_list("id", "title"))
        )
