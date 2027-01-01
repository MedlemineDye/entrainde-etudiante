# Tests automatiques des règles principales
from django.core import mail
from django.test import TestCase
from django.urls import reverse

from comptes.models import User
from .models import Matiere, Niveau, Probleme, ProfilAidant, Reponse, Vote
from .services import classement


class ReglesTests(TestCase):
    def setUp(self):
        # Données préparées avant chaque test
        self.etu = User.objects.create_user("etu", password="x")
        self.aide = User.objects.create_user("aide", "a@example.com", "x", role="aidant")
        self.m = Matiere.objects.create(nom="Maths")
        self.n = Niveau.objects.create(nom="L2")
        ProfilAidant.objects.create(utilisateur=self.aide, matiere=self.m, presentation="ok")
        self.p = Probleme.objects.create(titre="T", description="D", matiere=self.m,
                                         niveau=self.n, auteur=self.etu)
        self.r = Reponse.objects.create(probleme=self.p, auteur=self.aide, contenu="R")

    def test_visiteur_redirige(self):
        # Un visiteur est envoyé vers la connexion (302)
        rep = self.client.get(reverse("probleme_create"))
        self.assertEqual(rep.status_code, 302)

    def test_aidant_ne_publie_pas(self):
        # Un aidant n'a pas le droit de publier (403)
        self.client.force_login(self.aide)
        self.assertEqual(self.client.get(reverse("probleme_create")).status_code, 403)

    def test_email_envoye(self):
        # Publier un problème prévient l'aidant
        self.client.force_login(self.etu)
        self.client.post(reverse("probleme_create"), {
            "titre": "A", "description": "B", "matiere": self.m.pk, "niveau": self.n.pk})
        self.assertEqual(len(mail.outbox), 1)

    def test_circuit_et_reputation(self):
        # Statut résolu, puis 25 (acceptée) + 10 (vote) = 35 points
        self.client.force_login(self.etu)
        self.client.post(reverse("probleme_avancer", args=[self.p.pk]))
        self.client.post(reverse("reponse_accepter", args=[self.r.pk]))
        Vote.objects.create(reponse=self.r, auteur=self.etu)
        self.p.refresh_from_db()
        self.assertEqual(self.p.statut, "resolu")
        self.assertEqual(classement()[0]["points"], 35)

    def test_toutes_les_pages(self):
        # Les pages principales répondent sans erreur (200)
        self.client.force_login(self.etu)
        for nom in ["accueil", "probleme_list", "profil_list", "reponse_list", "vote_list",
                    "seance_list", "ouverts", "classement", "dashboard", "vote_create"]:
            self.assertEqual(self.client.get(reverse(nom)).status_code, 200, nom)
        for nom, pk in [("probleme_detail", self.p.pk), ("reponse_detail", self.r.pk)]:
            self.assertEqual(self.client.get(reverse(nom, args=[pk])).status_code, 200, nom)