from django import forms
from .models import Reservation
from CoursApp.models import Cours 
from django.utils import timezone

class ReservationForm(forms.ModelForm):
    class Meta:
        model = Reservation
        fields = ['cours', 'heureDebut', 'heurefin', 'statut', 'typeCours']
        widgets = {
            'heureDebut': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'heurefin': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }

class ReservationUpdateForm(forms.ModelForm):
    """Form for updating reservation status only"""
    class Meta:
        model = Reservation
        fields = ['statut']  # Only allow status changes
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Limit status choices for users
        self.fields['statut'].choices = [
            ('confirme', 'Confirmé'),
            ('annule', 'Annulé'),
        ]