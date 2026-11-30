"""
Testes automáticos do GeoLease. Rodar com:  python manage.py test

Cada teste confere um critério de aceitação das estórias EU01 a EU05
ou uma regra de negócio (RN01 a RN07).
"""
from datetime import date
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from .models import Contrato, Lancamento
from .servicos import resumo_financeiro
from .validadores import normalizar_cpf


class BaseTeste(TestCase):
    def setUp(self):
        self.usuario = User.objects.create_user("gestor", password="senha-forte-123")
        self.client.login(username="gestor", password="senha-forte-123")
        self.contrato = Contrato.objects.create(
            codigo="C-001",
            arrendante="Maria Souza",
            cpf="123.456.789-09",
            imovel="Sítio Boa Vista",
            data_inicio=date(2026, 1, 1),
            data_fim=date(2028, 12, 31),
        )

    def dados_contrato(self, **extra):
        dados = {
            "codigo": "C-002",
            "arrendante": "José Lima",
            "cpf": "98765432100",
            "imovel": "Fazenda Serra",
            "data_inicio": "2026-03-01",
            "data_fim": "2029-02-28",
        }
        dados.update(extra)
        return dados


class AutenticacaoTeste(BaseTeste):
    """EU01 / RN01"""

    def test_sem_login_redireciona_para_login(self):
        self.client.logout()
        resposta = self.client.get(reverse("contratos:lista"))
        self.assertEqual(resposta.status_code, 302)
        self.assertIn(reverse("login"), resposta.url)

    def test_login_valido_leva_para_lista(self):
        self.client.logout()
        resposta = self.client.post(
            reverse("login"), {"username": "gestor", "password": "senha-forte-123"}
        )
        self.assertRedirects(resposta, reverse("contratos:lista"))

    def test_login_invalido_mostra_mensagem(self):
        self.client.logout()
        resposta = self.client.post(reverse("login"), {"username": "gestor", "password": "errada"})
        self.assertContains(resposta, "Usuário ou senha inválidos")


class CadastroContratoTeste(BaseTeste):
    """EU02 / UC01"""

    def test_cadastra_contrato_valido(self):
        resposta = self.client.post(reverse("contratos:novo"), self.dados_contrato())
        novo = Contrato.objects.get(codigo="C-002")
        self.assertRedirects(resposta, novo.get_absolute_url())

    def test_rejeita_codigo_repetido(self):
        resposta = self.client.post(reverse("contratos:novo"), self.dados_contrato(codigo="C-001"))
        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, "Já existe um contrato com este código.")
        self.assertEqual(Contrato.objects.filter(codigo="C-001").count(), 1)

    def test_rejeita_cpf_invalido(self):
        resposta = self.client.post(reverse("contratos:novo"), self.dados_contrato(cpf="111.222.333-44"))
        self.assertContains(resposta, "os dígitos verificadores não conferem")
        self.assertFalse(Contrato.objects.filter(codigo="C-002").exists())

    def test_cpf_e_gravado_formatado(self):
        self.client.post(reverse("contratos:novo"), self.dados_contrato(cpf="98765432100"))
        self.assertEqual(Contrato.objects.get(codigo="C-002").cpf, "987.654.321-00")

    def test_rejeita_fim_antes_do_inicio(self):
        resposta = self.client.post(
            reverse("contratos:novo"),
            self.dados_contrato(data_inicio="2027-01-01", data_fim="2026-01-01"),
        )
        self.assertContains(resposta, "não pode ser anterior ao início")
        self.assertFalse(Contrato.objects.filter(codigo="C-002").exists())


class LancamentoTeste(BaseTeste):
    """EU03 / UC01"""

    def url(self):
        return reverse("contratos:lancar", kwargs={"pk": self.contrato.pk})

    def test_lanca_valor_valido(self):
        resposta = self.client.post(self.url(), {"valor": "1500.50", "competencia": "2026-05"})
        self.assertRedirects(resposta, self.contrato.get_absolute_url())
        lancamento = Lancamento.objects.get()
        self.assertEqual(lancamento.competencia, date(2026, 5, 1))
        self.assertEqual(lancamento.valor, Decimal("1500.50"))

    def test_rejeita_valor_zero(self):
        resposta = self.client.post(self.url(), {"valor": "0", "competencia": "2026-05"})
        self.assertContains(resposta, "O valor deve ser maior que zero.")
        self.assertFalse(Lancamento.objects.exists())

    def test_rejeita_competencia_repetida(self):
        self.client.post(self.url(), {"valor": "100.00", "competencia": "2026-05"})
        resposta = self.client.post(self.url(), {"valor": "200.00", "competencia": "2026-05"})
        self.assertContains(resposta, "já tem um valor lançado para essa competência")
        self.assertEqual(Lancamento.objects.count(), 1)

    def test_rejeita_competencia_fora_da_vigencia(self):
        resposta = self.client.post(self.url(), {"valor": "100.00", "competencia": "2025-12"})
        self.assertContains(resposta, "dentro da vigência do contrato")
        self.assertFalse(Lancamento.objects.exists())

    def test_contrato_inexistente_da_404(self):
        resposta = self.client.get(reverse("contratos:lancar", kwargs={"pk": 9999}))
        self.assertEqual(resposta.status_code, 404)


class ConsultaTeste(BaseTeste):
    """EU04, EU05 / UC02"""

    def test_filtro_por_nome(self):
        Contrato.objects.create(**{**self.dados_contrato(), "data_inicio": date(2026, 3, 1), "data_fim": date(2029, 2, 28)})
        resposta = self.client.get(reverse("contratos:lista"), {"q": "maria"})
        self.assertContains(resposta, "C-001")
        self.assertNotContains(resposta, "C-002")

    def test_filtro_sem_resultado_mostra_mensagem(self):
        resposta = self.client.get(reverse("contratos:lista"), {"q": "inexistente"})
        self.assertContains(resposta, "Nenhum contrato encontrado. Revise o filtro.")

    def test_busca_por_cpf_sem_pontuacao(self):
        resposta = self.client.get(reverse("contratos:lista"), {"q": "12345678909"})
        self.assertContains(resposta, "C-001")

    def test_resumo_soma_os_valores(self):
        Lancamento.objects.create(contrato=self.contrato, valor=Decimal("100.00"), competencia=date(2026, 1, 1))
        Lancamento.objects.create(contrato=self.contrato, valor=Decimal("250.50"), competencia=date(2026, 2, 1))
        resumo = resumo_financeiro(self.contrato)
        self.assertEqual(resumo["total"], Decimal("350.50"))
        self.assertEqual(resumo["quantidade"], 2)

    def test_resumo_sem_lancamentos_e_zero(self):
        self.assertEqual(resumo_financeiro(self.contrato)["total"], Decimal("0.00"))

    def test_detalhe_inexistente_da_404(self):
        resposta = self.client.get(reverse("contratos:detalhe", kwargs={"pk": 9999}))
        self.assertEqual(resposta.status_code, 404)


class ValidadorCpfTeste(SimpleTestCase):
    """RN06 — teste da função, sem banco de dados"""

    def test_aceita_cpf_valido_e_formata(self):
        self.assertEqual(normalizar_cpf("12345678909"), "123.456.789-09")

    def test_rejeita_digitos_repetidos(self):
        with self.assertRaises(ValidationError):
            normalizar_cpf("111.111.111-11")

    def test_rejeita_tamanho_errado(self):
        with self.assertRaises(ValidationError):
            normalizar_cpf("123.456.789")
