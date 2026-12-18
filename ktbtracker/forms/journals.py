from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Hidden
from django import forms

from ktbtracker.models import JournalPost


class JournalForm(forms.ModelForm):
    class Meta:
        model = JournalPost
        fields = ('title', 'content')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # --- Crispy Forms ---
        self.helper = FormHelper()
        self.helper.form_tag = False
        self.helper.layout = Layout(
            Hidden("id", self.instance.id),
            "title",
            "content",
        )
