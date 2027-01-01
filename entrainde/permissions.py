from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin


class RoleRequis(LoginRequiredMixin, UserPassesTestMixin):
    """role = 'etudiant' ou 'aidant'. L'administrateur passe toujours."""
    role = None

    def test_func(self):
        u = self.request.user
        return u.est_admin or u.role == self.role


class ProprietaireRequis(LoginRequiredMixin, UserPassesTestMixin):
    champ_proprietaire = "auteur"

    def test_func(self):
        u = self.request.user
        return u.est_admin or getattr(self.get_object(), self.champ_proprietaire) == u