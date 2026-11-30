# RF02 — Cadastrar contrato

| Item | Valor |
| --- | --- |
| Caso de uso | UC01 — Cadastrar Contrato e Lançar Valor (independente) |
| Estória | EU02 |
| Regras | RN01, RN02, RN03, RN06 |
| App | `contratos` |
| Model | `Contrato` (`contratos/models.py`) |
| Form | `ContratoForm` (`contratos/forms.py`) |
| View | `ContratoCreateView` (`contratos/views.py`) |
| Template | `templates/contratos/contrato_form.html` |
| URL | `/contratos/novo/` |

## Como funciona

1. Na lista de contratos, o usuário clica em **+ Novo contrato**.
2. Preenche código, arrendante, CPF, imóvel, início e fim da vigência.
3. Clica em **Salvar**.
4. O sistema valida, grava o contrato no PostgreSQL e abre a página de detalhe dele.

## Campos

| Campo | Tipo no banco | Regra |
| --- | --- | --- |
| `codigo` | varchar(20), único | Não pode repetir (RN02) |
| `arrendante` | varchar(150) | Obrigatório |
| `cpf` | varchar(14) | CPF válido; gravado como 000.000.000-00 (RN06) |
| `imovel` | varchar(150) | Obrigatório |
| `data_inicio` | date | Obrigatório |
| `data_fim` | date | Não pode ser anterior a `data_inicio` (RN03) |

## Erros tratados

| Situação | Exceção | Onde | Mensagem |
| --- | --- | --- | --- |
| Código já existe | `ValidationError` (validação única do form) e `IntegrityError` (se dois salvarem ao mesmo tempo) | `ContratoForm`, `ContratoCreateView.form_valid` | "Já existe um contrato com este código." |
| Fim antes do início | `ValidationError` | `Contrato.clean` | "O fim da vigência não pode ser anterior ao início." |
| CPF com dígitos errados | `ValidationError` | `validadores.normalizar_cpf` | "CPF inválido: os dígitos verificadores não conferem." |
| Campo vazio | `ValidationError` | validação padrão do Django | "Este campo é obrigatório." |

## Testes

`CadastroContratoTeste` e `ValidadorCpfTeste` em `contratos/tests.py`.
