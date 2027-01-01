from django.urls import path
from django.views.generic import TemplateView
from . import views_problemes as pb
urlpatterns = [
    path("", TemplateView.as_view(template_name="accueil.html"), name="accueil"),
     path("problemes/", pb.ProblemeList.as_view(), name="probleme_list"),
    path("problemes/ajouter/", pb.ProblemeCreate.as_view(), name="probleme_create"),
    path("problemes/<int:pk>/", pb.ProblemeDetail.as_view(), name="probleme_detail"),
    path("problemes/<int:pk>/modifier/", pb.ProblemeUpdate.as_view(), name="probleme_update"),
    path("problemes/<int:pk>/supprimer/", pb.ProblemeDelete.as_view(), name="probleme_delete"),
]