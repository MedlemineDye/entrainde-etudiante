# Tous les formulaires de l'application
from django import forms
from django.utils import timezone

from .models import Probleme, ProfilAidant, Reponse, SeanceAide, Vote


class ProblemeForm(forms.ModelForm):
    class Meta:
        model = Probleme
        fields = ["titre", "description", "capture", "matiere", "niveau"]


class ProfilForm(forms.ModelForm):
    class Meta:
        model = ProfilAidant
        fields = ["matiere", "presentation", "disponible"]

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user

    def clean_matiere(self):
        # Un seul profil par matière
        matiere = self.cleaned_data["matiere"]
        doublon = ProfilAidant.objects.filter(
            utilisateur=self.instance.utilisateur_id or self.user.pk, matiere=matiere
        ).exclude(pk=self.instance.pk)
        if doublon.exists():
            raise forms.ValidationError("Un profil existe déjà pour cette matière.")
        return matiere


class ChoixProblemeMixin:
    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        # Les problèmes résolus ne sont pas proposés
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
        # Ni ses propres réponses, ni un second vote
        self.fields["reponse"].queryset = Reponse.objects.exclude(
            auteur=user).exclude(votes__auteur=user)