"""Rotas do app contratos (ver a matriz de rastreabilidade)."""
from django.urls import path

from . import views

app_name = "contratos"

urlpatterns = [
    path("", views.ContratoListView.as_view(), name="lista"),  # RF04 /contratos/
    path("novo/", views.ContratoCreateView.as_view(), name="novo"),  # RF02 /contratos/novo/
    path("<int:pk>/", views.ContratoDetailView.as_view(), name="detalhe"),  # RF05 /contratos/<pk>/
    path(
        "<int:pk>/lancamentos/novo/",
        views.LancamentoCreateView.as_view(),
        name="lancar",
    ),  # RF03 /contratos/<pk>/lancamentos/novo/
]
