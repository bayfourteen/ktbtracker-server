import logging
from datetime import datetime

from crispy_bootstrap5.bootstrap5 import Switch
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Fieldset, Hidden, Layout
from django import forms
from django.forms import fields

from ktbtracker.models import Cycle, Requirements, Tracking

#TRACKING_NAMES = OrderedDict({e.key: e.title for e in Requirements})

INTEGER_INPUT_WIDGET = forms.NumberInput(attrs={"min": "0", "step": "1", "pattern": r"^\d+$"})
FLOAT_INPUT_WIDGET = forms.NumberInput(attrs={"min": "0", "pattern": r"^\d+(?:\.\d+)?$"})

logger = logging.getLogger(__name__)


class TrackingForm(forms.ModelForm):
    class Meta:
        model = Tracking
        fields = (Requirements.TRACKING_NAMES().keys())

    tracking_date = forms.DateField(widget=forms.DateInput(attrs={"class": "datepicker"}))

    def __init__(self, *args, **kwargs):
        self.cycle = kwargs.pop("cycle", None)
        self.candidate = kwargs.pop("candidate", None)
        self.tracking_date = kwargs.pop("tracking_date", None) or datetime.now().date().today()
        super().__init__(*args, **kwargs)

        # Assume all fields are float or integer
        for e in [e for e in Requirements]:
            if isinstance(self.fields[e.key], fields.FloatField):
                self.fields[e.key] = forms.FloatField(
                    label=e.title,
                    widget=forms.NumberInput(
                        attrs=dict(
                            **self.fields[e.key].widget.attrs
                        )
                    ),
                    min_value=0,
                    required=False
                )
            else:
                self.fields[e.key] = forms.IntegerField(
                    label=e.title,
                    widget=forms.NumberInput(
                        attrs=dict(
                            **self.fields[e.key].widget.attrs, 
                            pattern=r"^\d+$")
                    ),
                    min_value=0,
                    step_size=1,
                    required=False
                )

        # Override any valid CLASS/OTHER fields as BooleanField
        for e in [e for e in (Requirements.CLASS() + Requirements.OTHER())]:
            logger.info(f"{e.key} {getattr(self.instance, e.key, None)}")
            self.fields[e.key] = forms.BooleanField(
                label=e.title,
                widget=forms.CheckboxInput(
                    attrs=dict(
                        **self.fields[e.key].widget.attrs
                    ),
                    check_test=lambda value: value and value > 0),
                
                disabled=(
                        (self.tracking_date.weekday() > 5) or
                        (self.tracking_date.weekday() == 5 and e.key != "class_saturday") or
                        (self.tracking_date.weekday() < 5 and e.key == "class_saturday")
                ),
                required=False)

        # Remove any invalid fields
        if self.candidate:
            for name in [e.key for e in Requirements
                         if getattr(self.candidate.cycle.requirements, e.key, 0) == 0]:
                del self.fields[name]

        # --- Crispy Forms ---
        self.helper = FormHelper()
        self.helper.form_tag = False
        self.helper.layout = Layout(
            Hidden("id", self.instance.id),
            Hidden("tracking_date", self.instance.tracking_date),
            Hidden("candidate", self.instance.candidate_id),
            Fieldset(
                "Physical Requirements",
                *[e.key for e in Requirements.PHYSICAL()
                  if getattr(self.candidate.cycle.requirements, e.key, 0) > 0],
            ),
            Fieldset(
                "Class Requirements",
                *[Switch(e.key, wrapper_class="form-check-reverse") for e in Requirements.CLASS()
                  if getattr(self.candidate.cycle.requirements, e.key, 0) > 0],
            ),
            Fieldset(
                "Other Requirements",
                *[Switch(e.key, wrapper_class="form-check-reverse") for e in Requirements.OTHER()
                  if getattr(self.candidate.cycle.requirements, e.key, 0) > 0]
            )
        )
