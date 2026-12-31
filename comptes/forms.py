from django.contrib.auth.forms import UserCreationForm

from .models import User


class InscriptionForm(UserCreationForm):
    class Meta:
        model = User
        fields = ["username", "email", "role"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["email"].required = True