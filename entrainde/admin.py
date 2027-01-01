# Rend les tables visibles dans /admin/
from django.contrib import admin

from .models import Matiere, Niveau, Probleme, ProfilAidant, Reponse, SeanceAide, Vote

# Affichage simple pour ces tables
admin.site.register([Matiere, Niveau, ProfilAidant, Reponse, Vote, SeanceAide])


# Affichage détaillé pour les problèmes : colonnes, filtres et recherche
@admin.register(Probleme)
class ProblemeAdmin(admin.ModelAdmin):
    list_display = ["titre", "matiere", "niveau", "auteur", "statut", "date"]
    list_filter = ["statut", "matiere", "niveau"]
    search_fields = ["titre", "description"]