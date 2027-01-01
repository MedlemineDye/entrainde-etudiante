from django.urls import path
from django.views.generic import TemplateView
from . import views_problemes as pb
from . import views_activites as ac
from . import views_suivi as sv
urlpatterns = [
    path("", TemplateView.as_view(template_name="accueil.html"), name="accueil"),
     path("problemes/", pb.ProblemeList.as_view(), name="probleme_list"),
    path("problemes/ajouter/", pb.ProblemeCreate.as_view(), name="probleme_create"),
    path("problemes/<int:pk>/", pb.ProblemeDetail.as_view(), name="probleme_detail"),
    path("problemes/<int:pk>/modifier/", pb.ProblemeUpdate.as_view(), name="probleme_update"),
    path("problemes/<int:pk>/supprimer/", pb.ProblemeDelete.as_view(), name="probleme_delete"),
]

for nom, prefixe in [("Reponse", "reponse"), ("Vote", "vote"), ("Seance", "seance")]:
    urlpatterns += [
        path(f"{prefixe}s/", getattr(ac, f"{nom}List").as_view(), name=f"{prefixe}_list"),
        path(f"{prefixe}s/ajouter/", getattr(ac, f"{nom}Create").as_view(), name=f"{prefixe}_create"),
        path(f"{prefixe}s/<int:pk>/", getattr(ac, f"{nom}Detail").as_view(), name=f"{prefixe}_detail"),
    ]

    # Adresses des pages de suivi

    urlpatterns += [
    path("ouverts/", sv.ouverts, name="ouverts"),
    path("classement/", sv.page_classement, name="classement"),
    path("tableau-de-bord/", sv.dashboard, name="dashboard"),
]