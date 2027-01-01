from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView, ListView

from .forms import ReponseForm, SeanceForm, VoteForm
from .models import Reponse, SeanceAide, Vote
from .permissions import RoleRequis


class Liste(LoginRequiredMixin, ListView):
    template_name = "activites/liste.html"
    detail_url = create_url = titre = ""

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update(detail_url=self.detail_url, create_url=self.create_url, titre=self.titre)
        return ctx


class Detail(LoginRequiredMixin, DetailView):
    template_name = "activites/detail.html"


class Creation(RoleRequis, CreateView):
    template_name = "form.html"
    champ_auteur = "auteur"

    def get_form_kwargs(self):
        return {**super().get_form_kwargs(), "user": self.request.user}

    def form_valid(self, form):
        setattr(form.instance, self.champ_auteur, self.request.user)
        return super().form_valid(form)


class ReponseList(Liste):
    model = Reponse
    titre, detail_url, create_url = "Réponses", "reponse_detail", "reponse_create"


class ReponseDetail(Detail):
    model = Reponse


class ReponseCreate(Creation):
    role = "aidant"
    form_class = ReponseForm
    success_url = reverse_lazy("reponse_list")


class VoteList(Liste):
    model = Vote
    titre, detail_url, create_url = "Votes", "vote_detail", "vote_create"


class VoteDetail(Detail):
    model = Vote


class VoteCreate(Creation):
    role = "etudiant"
    form_class = VoteForm
    success_url = reverse_lazy("vote_list")


class SeanceList(Liste):
    model = SeanceAide
    titre, detail_url, create_url = "Séances d'aide", "seance_detail", "seance_create"


class SeanceDetail(Detail):
    model = SeanceAide


class SeanceCreate(Creation):
    role = "aidant"
    champ_auteur = "aidant"
    form_class = SeanceForm
    success_url = reverse_lazy("seance_list")