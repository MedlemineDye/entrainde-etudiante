# Commande « python manage.py demo » : crée des données d'exemple (usage local)
from django.core.management.base import BaseCommand

from comptes.models import User
from entrainde.models import Matiere, Niveau, Probleme, ProfilAidant, Reponse, Vote


class Command(BaseCommand):
    help = "Crée des données de démonstration (usage local uniquement)."

    def handle(self, *args, **options):
        # Crée un compte seulement s'il n'existe pas
        def compte(nom, role):
            u, nouveau = User.objects.get_or_create(
                username=nom, defaults={"role": role, "email": f"{nom}@example.com"})
            if nouveau:
                u.set_password("Demo-2026!")  # Mot de passe chiffré dans la base
                u.save()
            return u

        etu, aide = compte("etudiant1", "etudiant"), compte("aidant1", "aidant")

        # Données de référence
        maths, _ = Matiere.objects.get_or_create(nom="Mathématiques")
        l2, _ = Niveau.objects.get_or_create(nom="L2")

        # Profil, problème, réponse et vote
        ProfilAidant.objects.get_or_create(
            utilisateur=aide, matiere=maths, defaults={"presentation": "Étudiant en L3"})
        p, _ = Probleme.objects.get_or_create(
            titre="Calculer une intégrale", auteur=etu,
            defaults={"description": "Bloqué sur x·ln(x).", "matiere": maths, "niveau": l2})
        r, _ = Reponse.objects.get_or_create(
            probleme=p, auteur=aide, defaults={"contenu": "Utilise une intégration par parties."})
        Vote.objects.get_or_create(reponse=r, auteur=etu)
        self.stdout.write("Données créées.")