"""
Regras de consulta do GeoLease (UC02), separadas das views para manter a modularização.

As views só chamam estas funções; assim a lógica de busca e de soma fica
em um lugar só e pode ser testada sem passar pela interface.
"""
import re
from decimal import Decimal

from django.db.models import DecimalField, Q, QuerySet, Sum, Value
from django.db.models.functions import Coalesce

from .models import Contrato
from .validadores import formatar_cpf


def filtrar_contratos(contratos: QuerySet, termo: str) -> QuerySet:
    """
    Filtra contratos por código, nome do arrendante ou CPF (RF04).

    Estrutura de dados — QuerySet:
    - Motivo da escolha: o QuerySet é avaliado de forma preguiçosa, então o
      filtro vira um único SELECT ... WHERE no PostgreSQL, em vez de trazer
      todos os contratos para a memória e filtrar em Python.
    - Papel da estrutura: é a coleção ordenada de contratos que a ListView
      pagina e mostra na tabela da Tela 2.

    Se o termo vier vazio, devolve a lista completa (cenário alternativo A1).
    Um CPF completo é encontrado com ou sem pontuação: "12345678909" acha o
    contrato gravado como "123.456.789-09".
    """
    termo = (termo or "").strip()
    if not termo:
        return contratos
    filtro = Q(codigo__icontains=termo) | Q(arrendante__icontains=termo) | Q(cpf__icontains=termo)
    digitos = re.sub(r"\D", "", termo)
    if len(digitos) == 11:
        filtro |= Q(cpf=formatar_cpf(digitos)) | Q(cpf=digitos)
    return contratos.filter(filtro)


def resumo_financeiro(contrato: Contrato) -> dict:
    """
    Monta o resumo de valores de um contrato para a tela de detalhe (RF05).

    Estrutura de dados — lista de lançamentos:
    - Motivo da escolha: uma lista mantém a ordem por competência (do mês mais
      antigo para o mais recente) e pode ser percorrida várias vezes no
      template sem repetir a consulta ao banco.
    - Papel da estrutura: alimenta as linhas da tabela "Competência | Valor".

    Estrutura de dados — dicionário de resumo:
    - Motivo da escolha: o dicionário junta, por nome, valores de tipos
      diferentes (lista, Decimal e int) num único objeto que o template acessa
      com resumo.total, resumo.lancamentos e resumo.quantidade.
    - Papel da estrutura: é o "pacote" de saída do UC02 entregue à view.

    O total vem de um SUM feito no próprio PostgreSQL, para refletir exatamente
    o que está gravado (RN05). Coalesce garante 0,00 quando não há lançamentos.
    """
    lancamentos = list(contrato.lancamentos.order_by("competencia"))
    total = contrato.lancamentos.aggregate(
        total=Coalesce(
            Sum("valor"),
            Value(Decimal("0.00")),
            output_field=DecimalField(max_digits=14, decimal_places=2),
        )
    )["total"]
    return {
        "lancamentos": lancamentos,
        "total": total,
        "quantidade": len(lancamentos),
    }
