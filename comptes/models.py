from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        ETUDIANT = "etudiant", "Étudiant"
        AIDANT = "aidant", "Aidant"

    role = models.CharField(max_length=10, choices=Role.choices, default=Role.ETUDIANT)

    @property
    def est_admin(self):
        return self.is_superuser

    @property
    def est_etudiant(self):
        return self.role == self.Role.ETUDIANT

    @property
    def est_aidant(self):
        return self.role == self.Role.AIDANT