# RF03 — Lançar valor de arrendamento

| Item | Valor |
| --- | --- |
| Caso de uso | UC01 — Cadastrar Contrato e Lançar Valor (independente) |
| Estória | EU03 |
| Regras | RN01, RN05, RN07 |
| App | `contratos` |
| Model | `Lancamento` (`contratos/models.py`) |
| Form | `LancamentoForm` (`contratos/forms.py`) |
| View | `LancamentoCreateView` (`contratos/views.py`) |
| Template | `templates/contratos/lancamento_form.html` |
| URL | `/contratos/<pk>/lancamentos/novo/` |

## Como funciona

1. No detalhe de um contrato, o usuário clica em **Lançar valor**.
2. Informa o valor em R$ e a competência (mês/ano).
3. Clica em **Confirmar**.
4. O sistema valida, grava o lançamento ligado ao contrato e volta ao detalhe com o total atualizado.

A competência é guardada como o 1º dia do mês (ex.: maio/2026 vira 2026-05-01).

## Erros tratados

| Situação | Exceção | Onde | Mensagem |
| --- | --- | --- | --- |
| Valor zero ou negativo | `ValidationError` | `MinValueValidator` do campo `valor` | "O valor deve ser maior que zero." |
| Competência fora da vigência | `ValidationError` | `Lancamento.clean` | "A competência deve estar dentro da vigência do contrato (...)." |
| Mesmo mês lançado duas vezes | `IntegrityError` | restrição única no PostgreSQL, tratada em `LancamentoCreateView.form_valid` | "Este contrato já tem um valor lançado para essa competência." |
| Contrato inexistente na URL | `Http404` | `get_object_or_404` | Página 404 |

## Testes

`LancamentoTeste` em `contratos/tests.py`.
