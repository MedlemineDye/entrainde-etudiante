# Pages des profils d'aidants : liste, détail, ajout, modification, suppression
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import ProfilForm
from .models import ProfilAidant
from .permissions import ProprietaireRequis, RoleRequis


class AvecUtilisateur:
    # Réglages communs à l'ajout et à la modification
    form_class = ProfilForm
    template_name = "form.html"
    success_url = reverse_lazy("profil_list")

    def get_form_kwargs(self):
        return {**super().get_form_kwargs(), "user": self.request.user}


class ProfilList(LoginRequiredMixin, ListView):
    queryset = ProfilAidant.objects.select_related("utilisateur", "matiere")
    template_name = "profils/liste.html"


class ProfilDetail(LoginRequiredMixin, DetailView):
    model = ProfilAidant
    template_name = "profils/detail.html"


class ProfilCreate(RoleRequis, AvecUtilisateur, CreateView):
    role = "aidant"

    def form_valid(self, form):
        form.instance.utilisateur = self.request.user
        return super().form_valid(form)


class ProfilUpdate(ProprietaireRequis, AvecUtilisateur, UpdateView):
    model = ProfilAidant
    champ_proprietaire = "utilisateur"


class ProfilDelete(ProprietaireRequis, DeleteView):
    model = ProfilAidant
    champ_proprietaire = "utilisateur"
    template_name = "confirmer.html"
    success_url = reverse_lazy("profil_list")