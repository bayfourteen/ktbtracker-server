from crispy_forms.bootstrap import UneditableField
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Div, Field, Fieldset, Hidden, Layout
from django import forms
from django.utils.translation import gettext as _

from ktbtracker.models import Candidate


class CandidateForm(forms.ModelForm):
    class Meta:
        model = Candidate
        fields = "__all__"
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # --- Crispy Forms ---
        self.helper = FormHelper()
        self.helper.form_tag = False
        self.helper.layout = Layout(
            Hidden("id", self.instance.id),
            UneditableField("user"),
            UneditableField("cycle"),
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
