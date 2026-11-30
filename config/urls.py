"""Rotas principais do GeoLease."""
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path
from django.views.generic import RedirectView

urlpatterns = [
    path("", RedirectView.as_view(pattern_name="contratos:lista", permanent=False)),
    # RF01 – Autenticar usuário (app nativo django.contrib.auth)
    path("login/", auth_views.LoginView.as_view(), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    # RF02 a RF05 – app contratos
    path("contratos/", include("contratos.urls")),
    path("admin/", admin.site.urls),
]
