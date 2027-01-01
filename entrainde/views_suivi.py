# Les pages de suivi : problèmes ouverts, classement, tableau de bord
from datetime import timedelta

from django.db.models import Count, Min, Q
from django.shortcuts import render

from .models import Matiere, Niveau, Probleme
from .services import classement


def filtre(request, nom):
    # Lit un filtre dans l'adresse ; ignore les valeurs non numériques
    valeur = request.GET.get(nom, "")
    return int(valeur) if valeur.isdecimal() else None


def contexte_filtres(request):
    # Données communes aux listes de filtrage
    return {"matieres": Matiere.objects.all(), "niveaux": Niveau.objects.all(),
            "m": filtre(request, "matiere"), "n": filtre(request, "niveau")}


def ouverts(request):
    ctx = contexte_filtres(request)
    qs = Probleme.objects.filter(statut="ouvert").select_related("matiere", "niveau")
    # Filtres par matière et par niveau
    if ctx["m"]:
        qs = qs.filter(matiere_id=ctx["m"])
    if ctx["n"]:
        qs = qs.filter(niveau_id=ctx["n"])
    ctx.update(problemes=qs.order_by("-date"), total=qs.count())
    return render(request, "suivi/ouverts.html", ctx)


def page_classement(request):
    ctx = contexte_filtres(request)
    ctx["lignes"] = classement(ctx["m"])  # Calcul fait dans services.py
    ctx["total"] = sum(x["points"] for x in ctx["lignes"])
    return render(request, "suivi/classement.html", ctx)


def dashboard(request):
    ctx = contexte_filtres(request)
    problemes, matieres = Probleme.objects.all(), Matiere.objects.all()
    if ctx["m"]:
        problemes = problemes.filter(matiere_id=ctx["m"])
        matieres = matieres.filter(pk=ctx["m"])
    # Nombre de problèmes résolus par matière
    stats = matieres.annotate(
        resolus=Count("problemes", filter=Q(problemes__statut="resolu"))).order_by("nom")
    # Délai entre le problème et sa première réponse
    delais = [p.premiere - p.date for p in
              problemes.annotate(premiere=Min("reponses__date")) if p.premiere]
    moyenne = sum(delais, timedelta()) / len(delais) if delais else None
    ctx.update(stats=stats, total=sum(s.resolus for s in stats),
               delai_heures=round(moyenne.total_seconds() / 3600, 1) if delais else None)
    return render(request, "suivi/dashboard.html", ctx)