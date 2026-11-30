"""Formulários de entrada de dados do UC01."""
from django import forms

from .models import Contrato, Lancamento


class BootstrapMixin:
    """Aplica a classe CSS do Bootstrap em todos os campos do formulário."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for campo in self.fields.values():
            campo.widget.attrs.setdefault("class", "form-control")


class ContratoForm(BootstrapMixin, forms.ModelForm):
    """Formulário da Tela 3 — Novo contrato (RF02)."""

    class Meta:
        model = Contrato
        fields = ["codigo", "arrendante", "cpf", "imovel", "data_inicio", "data_fim"]
        widgets = {
            "codigo": forms.TextInput(attrs={"placeholder": "Ex.: C-001"}),
            "cpf": forms.TextInput(attrs={"placeholder": "000.000.000-00"}),
            "data_inicio": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "data_fim": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
        }


class LancamentoForm(BootstrapMixin, forms.ModelForm):
    """
    Formulário da Tela 4 — Lançar valor (RF03).

    A competência é digitada como mês/ano (campo HTML type="month", que envia
    "AAAA-MM"); o Django converte para a data do 1º dia daquele mês.
    """

    competencia = forms.DateField(
        label="Competência (mês/ano)",
        input_formats=["%Y-%m"],
        widget=forms.DateInput(attrs={"type": "month"}, format="%Y-%m"),
    )

    class Meta:
        model = Lancamento
        fields = ["valor", "competencia"]
        widgets = {
            "valor": forms.NumberInput(attrs={"step": "0.01", "min": "0.01", "placeholder": "0,00"}),
        }
