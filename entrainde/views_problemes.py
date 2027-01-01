from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView
from .forms import ProblemeForm
from .models import Probleme
from .permissions import ProprietaireRequis, RoleRequis
from .services import prevenir_aidants, reponses_classees

class ProblemeList(ListView):
    queryset = Probleme.objects.select_related("matiere", "niveau", "auteur")
    template_name = "problemes/liste.html"


class ProblemeDetail(DetailView):
    model = Probleme
    template_name = "problemes/detail.html"
    def get_context_data(self, **kwargs):
        # Envoie les réponses classées à la page
        ctx = super().get_context_data(**kwargs)
        ctx["reponses"] = reponses_classees(self.object)
        return ctx
    

class ProblemeCreate(RoleRequis, CreateView):
    role = "etudiant"
    form_class = ProblemeForm
    template_name = "form.html"

    def form_valid(self, form):
        form.instance.auteur = self.request.user  # Auteur connecté
        reponse_http = super().form_valid(form)   # Enregistrement
        prevenir_aidants(self.object)             # E-mail aux aidants
        return reponse_http

    def get_success_url(self):
        return reverse_lazy("probleme_detail", args=[self.object.pk])


class ProblemeUpdate(ProprietaireRequis, UpdateView):
    model = Probleme
    form_class = ProblemeForm
    template_name = "form.html"

    def get_success_url(self):
        return reverse_lazy("probleme_detail", args=[self.object.pk])


class ProblemeDelete(ProprietaireRequis, DeleteView):
    model = Probleme
    template_name = "confirmer.html"
    success_url = reverse_lazy("probleme_list")