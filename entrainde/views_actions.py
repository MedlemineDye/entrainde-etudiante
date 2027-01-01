# Les actions : avancer le statut et accepter une réponse
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect
from django.views.decorators.http import require_POST

from .models import Probleme, Reponse
from .services import accepter_reponse, avancer_statut


def verifier_auteur(user, probleme):
    # Seul l'auteur du problème ou l'admin est autorisé (sinon erreur 403)
    if not (user.est_admin or probleme.auteur == user):
        raise PermissionDenied


@login_required  # Il faut être connecté
@require_POST    # Seulement par un bouton de formulaire
def avancer(request, pk):
    # Ouvert -> En cours -> Résolu
    probleme = get_object_or_404(Probleme, pk=pk)
    verifier_auteur(request.user, probleme)
    avancer_statut(probleme)
    return redirect(probleme)


@login_required
@require_POST
def accepter(request, pk):
    # Accepte la réponse si le problème est « en cours »
    reponse = get_object_or_404(Reponse, pk=pk)
    verifier_auteur(request.user, reponse.probleme)
    if not accepter_reponse(reponse):
        messages.error(request, "Le problème doit être « en cours ».")
    return redirect(reponse.probleme)