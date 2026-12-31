from django.urls import reverse_lazy
from django.views.generic import CreateView

from .forms import InscriptionForm


class Inscription(CreateView):
    form_class = InscriptionForm
    template_name = "form.html"
    success_url = reverse_lazy("login")