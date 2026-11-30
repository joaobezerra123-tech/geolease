from django.apps import AppConfig


class ContratosConfig(AppConfig):
    """App que implementa o UC01 (cadastrar contrato e lançar valor) e o UC02 (consultar)."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "contratos"
    verbose_name = "Contratos de arrendamento"
