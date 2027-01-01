from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import ProblemeForm
from .models import Probleme
from .permissions import ProprietaireRequis, RoleRequis


class ProblemeList(ListView):
    queryset = Probleme.objects.select_related("matiere", "niveau", "auteur")
    template_name = "problemes/liste.html"


class ProblemeDetail(DetailView):
    model = Probleme
    template_name = "problemes/detail.html"


class ProblemeCreate(RoleRequis, CreateView):
    role = "etudiant"
    form_class = ProblemeForm
    template_name = "form.html"

    def form_valid(self, form):
        form.instance.auteur = self.request.user
        return super().form_valid(form)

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