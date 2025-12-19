from django import forms
from .models import Feedback

class FeedbackForm(forms.ModelForm):
    class Meta:
        model = Feedback
       
        fields = ["type", "description", "priorite", "note", "statut", "cible"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
            "note": forms.NumberInput(attrs={"min": 1, "max": 5}),
        }

    def clean(self):
        cleaned = super().clean()
        # faire appliquer les règles du modèle (note seulement si avis)
        self.instance.type = cleaned.get("type")
        self.instance.note = cleaned.get("note")
        self.instance.clean()
        return cleaned

