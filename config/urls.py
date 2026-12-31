from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path

from comptes.views import Inscription

urlpatterns = [
    path("admin/", admin.site.urls),
    path("inscription/", Inscription.as_view(), name="inscription"),
    path("connexion/", auth_views.LoginView.as_view(template_name="form.html"), name="login"),
    path("deconnexion/", auth_views.LogoutView.as_view(), name="logout"),
    path("", include("entrainde.urls")),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)