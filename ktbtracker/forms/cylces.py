from crispy_forms.helper import FormHelper
from crispy_forms.layout import Hidden, Layout
from django import forms

from ktbtracker.models import Cycle


class CycleForm(forms.ModelForm):
    class Meta:
        model = Cycle
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # --- Crispy Forms ---
        self.helper = FormHelper(self)
        self.helper.form_tag = False
        self.helper.layout = Layout(
            Hidden("id", self.instance.id),
        )
