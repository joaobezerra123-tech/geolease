# RF04 — Consultar e filtrar contratos

| Item | Valor |
| --- | --- |
| Caso de uso | UC02 — Consultar Contratos e Valores (dependente do UC01) |
| Estória | EU04 |
| Regras | RN01, RN04 |
| App | `contratos` |
| Model | `Contrato` |
| View | `ContratoListView` (`contratos/views.py`) |
| Serviço | `filtrar_contratos` (`contratos/servicos.py`) |
| Template | `templates/contratos/contrato_list.html` |
| URL | `/contratos/` (filtro: `/contratos/?q=<termo>`) |

## Como funciona

1. Depois do login, o usuário cai na lista de contratos, do mais recente para o mais antigo.
2. Digita um código, nome ou CPF no filtro e clica em **Buscar**.
3. O sistema mostra só os contratos correspondentes, 10 por página.
4. Clicar no código abre o detalhe do contrato.

O CPF completo é encontrado com ou sem pontuação (`12345678909` ou `123.456.789-09`).

## Estrutura de dados

`filtrar_contratos` devolve um **QuerySet**: o filtro vira um único `SELECT ... WHERE` no PostgreSQL, sem carregar todos os contratos na memória. A docstring da função explica o motivo da escolha e o papel da estrutura.

## Casos especiais

| Situação | O que o sistema faz |
| --- | --- |
| Filtro vazio | Mostra a lista completa |
| Nenhum resultado | "Nenhum contrato encontrado. Revise o filtro." (RN04) |
| Nenhum contrato cadastrado | "Nenhum contrato cadastrado ainda." |

## Testes

`ConsultaTeste` em `contratos/tests.py`.
