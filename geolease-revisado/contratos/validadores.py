"""
Validação e padronização do CPF do arrendante (RN06).

Fica num módulo próprio porque é usada em dois lugares: no formulário de
contrato (para validar e padronizar o que o usuário digita) e na busca da
lista de contratos (para achar o CPF com ou sem pontuação).
"""
import re

from django.core.exceptions import ValidationError


def _digito_verificador(digitos: list[int]) -> int:
    """
    Calcula um dígito verificador do CPF pelo algoritmo da Receita Federal.

    Estrutura de dados — lista de inteiros:
    - Motivo da escolha: o cálculo multiplica cada dígito por um peso que
      depende da posição; uma lista permite acessar cada dígito pela posição
      com enumerate() e reaproveitar a mesma lista para o segundo dígito,
      só acrescentando o primeiro dígito calculado no final.
    - Papel da estrutura: guarda os 9 (ou 10) dígitos sobre os quais o dígito
      verificador é calculado.
    """
    peso_inicial = len(digitos) + 1
    soma = sum(digito * (peso_inicial - posicao) for posicao, digito in enumerate(digitos))
    resto = (soma * 10) % 11
    return 0 if resto == 10 else resto


def formatar_cpf(digitos: str) -> str:
    """Recebe 11 dígitos e devolve no formato 000.000.000-00."""
    return f"{digitos[:3]}.{digitos[3:6]}.{digitos[6:9]}-{digitos[9:]}"


def normalizar_cpf(valor: str) -> str:
    """
    Valida o CPF e devolve no formato padrão 000.000.000-00.

    Aceita o CPF com ou sem pontuação. Todos os CPFs gravados ficam no mesmo
    formato, o que faz a busca por CPF funcionar de forma consistente.

    Tratamento de exceção — ValidationError:
    - Como é ativada: se o valor não tiver 11 dígitos, se os 11 dígitos forem
      iguais (ex.: 111.111.111-11) ou se os dígitos verificadores não
      conferirem, a função lança ValidationError.
    - Como é tratada: ContratoForm.clean_cpf() chama esta função durante
      form.is_valid(); o Django captura a exceção, liga a mensagem ao campo
      CPF e devolve o formulário para a tela, sem gravar nada.
    """
    digitos = re.sub(r"\D", "", valor or "")
    if len(digitos) != 11:
        raise ValidationError("O CPF deve ter 11 números.")
    if digitos == digitos[0] * 11:
        raise ValidationError("CPF inválido.")

    numeros = [int(caractere) for caractere in digitos]
    primeiro = _digito_verificador(numeros[:9])
    segundo = _digito_verificador(numeros[:9] + [primeiro])
    if numeros[9:] != [primeiro, segundo]:
        raise ValidationError("CPF inválido: os dígitos verificadores não conferem.")

    return formatar_cpf(digitos)
