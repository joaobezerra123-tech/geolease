"""
Modelos (camada de persistência) do GeoLease.

Duas classes mapeadas para tabelas do PostgreSQL pelo ORM do Django:
- Contrato: o contrato de arrendamento (entrada de dados do UC01).
- Lancamento: cada valor de arrendamento lançado em um contrato (também UC01).
O UC02 (consulta) lê essas duas tabelas.
"""
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, RegexValidator
from django.db import models
from django.urls import reverse

validar_cpf = RegexValidator(
    regex=r"^\d{3}\.?\d{3}\.?\d{3}-?\d{2}$",
    message="Informe o CPF no formato 000.000.000-00 ou só com os 11 números.",
)


class Contrato(models.Model):
    """Contrato de arrendamento entre o arrendante e a empresa (RF02)."""

    codigo = models.CharField(
        "código",
        max_length=20,
        unique=True,  # RN02: o código do contrato é único
        error_messages={"unique": "Já existe um contrato com este código."},
    )
    arrendante = models.CharField("arrendante", max_length=150)
    # O formato é conferido aqui; os dígitos verificadores, em validadores.py (RN06).
    cpf = models.CharField("CPF", max_length=14, validators=[validar_cpf])
    imovel = models.CharField("imóvel", max_length=150)
    data_inicio = models.DateField("início da vigência")
    data_fim = models.DateField("fim da vigência")
    criado_em = models.DateTimeField("criado em", auto_now_add=True)

    class Meta:
        ordering = ["-criado_em"]
        verbose_name = "contrato"
        verbose_name_plural = "contratos"

    def __str__(self):
        return f"{self.codigo} – {self.arrendante}"

    def get_absolute_url(self):
        return reverse("contratos:detalhe", kwargs={"pk": self.pk})

    def clean(self):
        """
        Valida a vigência do contrato (RN03).

        Tratamento de exceção:
        - Como é ativada: se a data final for anterior à inicial, este método
          lança ValidationError ligada ao campo data_fim.
        - Como é tratada: o ModelForm chama clean() durante form.is_valid(); a
          CreateView recebe o formulário inválido e o devolve à tela com a
          mensagem embaixo do campo "Fim da vigência". Nada é gravado no banco.
        """
        super().clean()
        if self.data_inicio and self.data_fim and self.data_fim < self.data_inicio:
            raise ValidationError(
                {"data_fim": "O fim da vigência não pode ser anterior ao início."}
            )


class Lancamento(models.Model):
    """Valor de arrendamento lançado em um contrato para um mês de competência (RF03)."""

    contrato = models.ForeignKey(
        Contrato,
        on_delete=models.CASCADE,
        related_name="lancamentos",
        verbose_name="contrato",
    )
    valor = models.DecimalField(
        "valor (R$)",
        max_digits=12,
        decimal_places=2,
        # RN05: só valores maiores que zero
        validators=[MinValueValidator(Decimal("0.01"), message="O valor deve ser maior que zero.")],
    )
    competencia = models.DateField(
        "competência",
        help_text="Guardada como o 1º dia do mês de referência.",
    )
    criado_em = models.DateTimeField("criado em", auto_now_add=True)

    class Meta:
        ordering = ["competencia"]
        verbose_name = "lançamento"
        verbose_name_plural = "lançamentos"
        constraints = [
            # Um contrato não pode ter dois lançamentos para o mesmo mês.
            models.UniqueConstraint(
                fields=["contrato", "competencia"],
                name="lancamento_unico_por_competencia",
            )
        ]

    def __str__(self):
        return f"{self.contrato.codigo} – {self.competencia:%m/%Y} – R$ {self.valor}"

    def clean(self):
        """
        Confere se a competência cai dentro da vigência do contrato (RN07).

        A comparação é feita por mês: um contrato de 15/03/2026 a 10/02/2028
        aceita competências de 03/2026 a 02/2028.

        Tratamento de exceção:
        - Como é ativada: se a competência for anterior ao mês de início ou
          posterior ao mês de fim da vigência, este método lança ValidationError
          ligada ao campo competencia.
        - Como é tratada: o LancamentoForm chama clean() durante form.is_valid();
          a LancamentoCreateView recebe o formulário inválido e mostra a mensagem
          embaixo do campo "Competência". Nada é gravado.

        getattr(..., None) evita erro quando o lançamento ainda não tem contrato
        (por exemplo, ao cadastrar pelo painel /admin/).
        """
        super().clean()
        contrato = getattr(self, "contrato", None)
        if not (contrato and contrato.data_inicio and contrato.data_fim and self.competencia):
            return
        primeiro_mes = contrato.data_inicio.replace(day=1)
        ultimo_mes = contrato.data_fim.replace(day=1)
        if not primeiro_mes <= self.competencia.replace(day=1) <= ultimo_mes:
            raise ValidationError(
                {
                    "competencia": (
                        f"A competência deve estar dentro da vigência do contrato "
                        f"({primeiro_mes:%m/%Y} a {ultimo_mes:%m/%Y})."
                    )
                }
            )
