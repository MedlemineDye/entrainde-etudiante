# La logique métier : statuts, réputation et e-mails
from django.core.mail import send_mass_mail
from django.db import transaction
from django.db.models import Count, Q

from .models import Probleme, ProfilAidant, Reponse, Vote

# Ordre des statuts : ouvert -> en cours -> résolu
SUIVANT = {Probleme.Statut.OUVERT: Probleme.Statut.EN_COURS,
           Probleme.Statut.EN_COURS: Probleme.Statut.RESOLU}


def avancer_statut(probleme):
    # Un problème résolu n'avance plus
    if probleme.statut in SUIVANT:
        probleme.statut = SUIVANT[probleme.statut]
        probleme.save(update_fields=["statut"])


@transaction.atomic  # Tout est enregistré, ou rien
def accepter_reponse(reponse):
    probleme = reponse.probleme
    # On accepte une réponse seulement si le problème est en cours
    if probleme.statut != Probleme.Statut.EN_COURS:
        return False
    reponse.acceptee = True
    reponse.save(update_fields=["acceptee"])
    avancer_statut(probleme)  # Le problème devient résolu
    return True


def reponses_classees(probleme):
    # La réponse acceptée d'abord, puis les plus utiles
    return (probleme.reponses.select_related("auteur")
            .annotate(utiles=Count("votes", filter=Q(votes__utile=True)),
                      inutiles=Count("votes", filter=Q(votes__utile=False)))
            .order_by("-acceptee", "-utiles", "inutiles", "date"))


def classement(matiere_id=None):
    """Points par (aidant, matière), calculés à partir des données."""
    reponses, votes = Reponse.objects.all(), Vote.objects.all()
    # Filtre facultatif par matière
    if matiere_id:
        reponses = reponses.filter(probleme__matiere_id=matiere_id)
        votes = votes.filter(reponse__probleme__matiere_id=matiere_id)
    points = {}
    # Chaque aidant ayant répondu commence à 0
    for aidant, matiere in reponses.values_list("auteur__username", "probleme__matiere__nom"):
        points.setdefault((aidant, matiere), 0)
    # Réponse acceptée : +25
    for aidant, matiere in reponses.filter(acceptee=True).values_list(
            "auteur__username", "probleme__matiere__nom"):
        points[(aidant, matiere)] += 25
    # Vote utile : +10, vote non utile : -2
    for aidant, matiere, utile in votes.values_list(
            "reponse__auteur__username", "reponse__probleme__matiere__nom", "utile"):
        points[(aidant, matiere)] += 10 if utile else -2
    lignes = [{"aidant": a, "matiere": m, "points": p} for (a, m), p in points.items()]
    return sorted(lignes, key=lambda x: (x["matiere"], -x["points"], x["aidant"]))


def prevenir_aidants(probleme):
    # E-mails des aidants qui ont un profil dans cette matière
    emails = (ProfilAidant.objects.filter(matiere=probleme.matiere)
              .exclude(utilisateur__email="")
              .values_list("utilisateur__email", flat=True))
    # Un message séparé par aidant
    send_mass_mail([(f"Nouveau problème en {probleme.matiere}", probleme.titre,
                     None, [e]) for e in emails])