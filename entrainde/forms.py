from django import forms

from .models import Probleme

from django.utils import timezone

from .models import Reponse, SeanceAide, Vote


class ProblemeForm(forms.ModelForm):
    class Meta:
        model = Probleme
        fields = ["titre", "description", "capture", "matiere", "niveau"]

class ChoixProblemeMixin:
    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["probleme"].queryset = Probleme.objects.exclude(statut="resolu")


class ReponseForm(ChoixProblemeMixin, forms.ModelForm):
    class Meta:
        model = Reponse
        fields = ["probleme", "contenu"]


class SeanceForm(ChoixProblemeMixin, forms.ModelForm):
    class Meta:
        model = SeanceAide
        fields = ["probleme", "date", "heure", "lieu"]
        widgets = {"date": forms.DateInput(attrs={"type": "date"}),
                   "heure": forms.TimeInput(attrs={"type": "time"})}

    def clean_date(self):
        date = self.cleaned_data["date"]
        if date < timezone.localdate():
            raise forms.ValidationError("La date ne peut pas être passée.")
        return date


class VoteForm(forms.ModelForm):
    class Meta:
        model = Vote
        fields = ["reponse", "utile"]

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["reponse"].queryset = Reponse.objects.exclude(
            auteur=user).exclude(votes__auteur=user)