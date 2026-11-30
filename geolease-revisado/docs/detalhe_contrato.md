# RF05 — Detalhar contrato com valores e total

| Item | Valor |
| --- | --- |
| Caso de uso | UC02 — Consultar Contratos e Valores (dependente do UC01) |
| Estória | EU05 |
| Regras | RN01, RN05 |
| App | `contratos` |
| Models | `Contrato`, `Lancamento` |
| View | `ContratoDetailView` (`contratos/views.py`) |
| Serviço | `resumo_financeiro` (`contratos/servicos.py`) |
| Template | `templates/contratos/contrato_detail.html` |
| URL | `/contratos/<pk>/` |

## Como funciona

1. O usuário clica em um contrato na lista.
2. O sistema mostra os dados do contrato, a tabela de lançamentos por competência e o total em R$.
3. Dali ele pode lançar um novo valor ou voltar à lista.

## Estruturas de dados

`resumo_financeiro` devolve um **dicionário** com três chaves:

| Chave | Tipo | Conteúdo |
| --- | --- | --- |
| `lancamentos` | lista | Lançamentos do contrato, do mês mais antigo ao mais recente |
| `total` | Decimal | Soma dos valores, calculada com `SUM` no PostgreSQL (RN05) |
| `quantidade` | int | Número de lançamentos |

A docstring da função explica por que foram escolhidas uma lista e um dicionário.

## Casos especiais

| Situação | O que o sistema faz |
| --- | --- |
| Contrato sem lançamentos | Mostra "Nenhum valor lançado." e total 0,00 |
| Contrato inexistente na URL | Página 404 (`Http404`) |

## Testes

`ConsultaTeste` em `contratos/tests.py`.
