from django.conf import settings
from django.db import models
from django.urls import reverse

User = settings.AUTH_USER_MODEL


class Matiere(models.Model):
    nom = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.nom


class Niveau(models.Model):
    nom = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.nom


class Probleme(models.Model):
    class Statut(models.TextChoices):
        OUVERT = "ouvert", "Ouvert"
        EN_COURS = "en_cours", "En cours"
        RESOLU = "resolu", "Résolu"

    titre = models.CharField(max_length=200)
    description = models.TextField()
    capture = models.ImageField(upload_to="captures/", blank=True)
    statut = models.CharField(max_length=10, choices=Statut.choices, default=Statut.OUVERT)
    date = models.DateTimeField(auto_now_add=True)
    matiere = models.ForeignKey(Matiere, on_delete=models.PROTECT, related_name="problemes")
    niveau = models.ForeignKey(Niveau, on_delete=models.PROTECT, related_name="problemes")
    auteur = models.ForeignKey(User, on_delete=models.CASCADE, related_name="problemes")

    class Meta:
        ordering = ["-date"]

    def __str__(self):
        return self.titre

    def get_absolute_url(self):
        return reverse("probleme_detail", args=[self.pk])


class ProfilAidant(models.Model):
    utilisateur = models.ForeignKey(User, on_delete=models.CASCADE, related_name="profils")
    matiere = models.ForeignKey(Matiere, on_delete=models.PROTECT, related_name="profils")
    presentation = models.TextField()
    disponible = models.BooleanField(default=True)

    class Meta:
        ordering = ["matiere__nom"]
        constraints = [models.UniqueConstraint(
            fields=["utilisateur", "matiere"], name="un_profil_par_matiere")]

    def __str__(self):
        return f"{self.utilisateur} - {self.matiere}"


class Reponse(models.Model):
    probleme = models.ForeignKey(Probleme, on_delete=models.CASCADE, related_name="reponses")
    auteur = models.ForeignKey(User, on_delete=models.CASCADE, related_name="reponses")
    contenu = models.TextField("réponse")
    date = models.DateTimeField(auto_now_add=True)
    acceptee = models.BooleanField(default=False)

    class Meta:
        ordering = ["-date"]
        constraints = [models.UniqueConstraint(
            fields=["probleme"], condition=models.Q(acceptee=True),
            name="une_seule_reponse_acceptee")]

    def __str__(self):
        return f"Réponse de {self.auteur} à « {self.probleme} »"


class Vote(models.Model):
    reponse = models.ForeignKey(Reponse, on_delete=models.CASCADE, related_name="votes")
    auteur = models.ForeignKey(User, on_delete=models.CASCADE, related_name="votes")
    utile = models.BooleanField(default=True)
    date = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date"]
        constraints = [models.UniqueConstraint(
            fields=["reponse", "auteur"], name="un_vote_par_reponse")]

    def __str__(self):
        return f"Vote de {self.auteur}"


class SeanceAide(models.Model):
    probleme = models.ForeignKey(Probleme, on_delete=models.CASCADE, related_name="seances")
    aidant = models.ForeignKey(User, on_delete=models.CASCADE, related_name="seances")
    date = models.DateField()
    heure = models.TimeField()
    lieu = models.CharField(max_length=150)
    cree_le = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["date", "heure"]

    def __str__(self):
        return f"Séance du {self.date} ({self.lieu})"