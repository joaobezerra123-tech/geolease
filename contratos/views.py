"""
Views (lógica de controle) do GeoLease.

UC01 – Cadastrar Contrato e Lançar Valor: ContratoCreateView, LancamentoCreateView
UC02 – Consultar Contratos e Valores:     ContratoListView, ContratoDetailView

Todas herdam LoginRequiredMixin (RN01): sem login, o usuário é mandado para /login/.
"""
from functools import cached_property

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404
from django.views.generic import CreateView, DetailView, ListView

from .forms import ContratoForm, LancamentoForm
from .models import Contrato, Lancamento
from .servicos import filtrar_contratos, resumo_financeiro


class ContratoListView(LoginRequiredMixin, ListView):
    """RF04 – Lista os contratos e aplica o filtro digitado (Tela 2)."""

    model = Contrato
    paginate_by = 10
    template_name = "contratos/contrato_list.html"

    def get_queryset(self):
        return filtrar_contratos(super().get_queryset(), self.request.GET.get("q", ""))

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto["q"] = self.request.GET.get("q", "")
        return contexto


class ContratoCreateView(LoginRequiredMixin, CreateView):
    """RF02 – Cadastra um contrato (Tela 3). Ao salvar, abre o detalhe do contrato."""

    model = Contrato
    form_class = ContratoForm
    template_name = "contratos/contrato_form.html"

    def form_valid(self, form):
        """
        Grava o contrato.

        Tratamento de exceção — IntegrityError:
        - Como é ativada: o formulário já confere se o código existe, mas se dois
          usuários salvarem o mesmo código ao mesmo tempo, o PostgreSQL recusa o
          segundo INSERT pela restrição UNIQUE e o Django lança IntegrityError.
        - Como é tratada: o bloco transaction.atomic() desfaz a operação, o erro
          é ligado ao campo "código" e o formulário volta para a tela.
        """
        try:
            with transaction.atomic():
                resposta = super().form_valid(form)
        except IntegrityError:
            form.add_error("codigo", "Já existe um contrato com este código.")
            return self.form_invalid(form)
        messages.success(self.request, f"Contrato {self.object.codigo} cadastrado.")
        return resposta


class ContratoDetailView(LoginRequiredMixin, DetailView):
    """
    RF05 – Mostra o contrato com seus lançamentos e o total (Tela 5).

    Tratamento de exceção — Http404:
    - Como é ativada: a DetailView busca o contrato pelo pk da URL; se ele não
      existe, o Django lança Contrato.DoesNotExist e a converte em Http404.
    - Como é tratada: o usuário vê a página 404 (cenário alternativo A4 do UC02),
      sem erro 500 e sem expor detalhes internos.
    """

    model = Contrato
    template_name = "contratos/contrato_detail.html"

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto["resumo"] = resumo_financeiro(self.object)
        return contexto


class LancamentoCreateView(LoginRequiredMixin, CreateView):
    """RF03 – Lança um valor de arrendamento em um contrato (Tela 4)."""

    model = Lancamento
    form_class = LancamentoForm
    template_name = "contratos/lancamento_form.html"

    @cached_property
    def contrato(self):
        """Contrato da URL; get_object_or_404 lança Http404 se o pk não existir."""
        return get_object_or_404(Contrato, pk=self.kwargs["pk"])

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        # O lançamento já nasce ligado ao contrato da URL.
        kwargs["instance"] = Lancamento(contrato=self.contrato)
        return kwargs

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto["contrato"] = self.contrato
        return contexto

    def form_valid(self, form):
        """
        Grava o lançamento.

        Tratamento de exceção — ValidationError (valor <= 0):
        - Como é ativada: o MinValueValidator do campo valor lança ValidationError
          durante form.is_valid().
        - Como é tratada: o Django chama form_invalid() antes de chegar aqui e a
          tela volta com a mensagem "O valor deve ser maior que zero." (RN05).

        Tratamento de exceção — IntegrityError (competência repetida):
        - Como é ativada: o campo contrato não está no formulário, então o
          Django não confere a restrição única (contrato, competência) na
          validação. Quem barra é o PostgreSQL, no INSERT, lançando IntegrityError.
        - Como é tratada: transaction.atomic() desfaz a tentativa, o erro é
          ligado ao campo competência e o formulário volta para a tela.
        """
        try:
            with transaction.atomic():
                resposta = super().form_valid(form)
        except IntegrityError:
            form.add_error(
                "competencia",
                "Este contrato já tem um valor lançado para essa competência.",
            )
            return self.form_invalid(form)
        messages.success(self.request, "Valor lançado com sucesso.")
        return resposta

    def get_success_url(self):
        return self.contrato.get_absolute_url()
