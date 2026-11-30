# GeoLease

Sistema web de gestão e consulta de arrendamentos, desenvolvido em **Django + PostgreSQL** para o Projeto da III Unidade da disciplina **Programação Avançada** (UFRN, 2026.2).

**Sistema em produção:** https://geolease.onrender.com

> O servidor gratuito do Render "dorme" sem uso. O primeiro acesso pode levar cerca de 50 segundos.

| | |
| --- | --- |
| Aluno | João Francisco da Silva Bezerra |
| Docente | Dr. Hertz Wilton de Castro Lins |
| Disciplina | Programação Avançada — 2026.2 |

## O que o sistema faz

O GeoLease substitui as planilhas de arrendamento por uma base única em PostgreSQL. Ele faz três coisas: autentica o usuário, grava contratos com seus valores e devolve esses dados numa consulta.

| Caso de uso | Tipo | O que faz |
| --- | --- | --- |
| Autenticar usuário | Pré-condição | Login e logout; sem login nenhuma tela abre |
| UC01 — Cadastrar Contrato e Lançar Valor | Independente (entrada de dados) | Cadastra o contrato (código, arrendante, CPF, imóvel, vigência) e lança valores em R$ por mês de competência |
| UC02 — Consultar Contratos e Valores | Dependente do UC01 (saída de dados) | Lista e filtra contratos por código, nome ou CPF e mostra o histórico de valores com o total |

### Regras de negócio

| ID | Regra |
| --- | --- |
| RN01 | Só usuários autenticados cadastram ou consultam |
| RN02 | O código do contrato é único |
| RN03 | O fim da vigência não pode ser anterior ao início |
| RN04 | Busca sem resultado mostra mensagem orientando a revisar o filtro |
| RN05 | Valores lançados são maiores que zero; o total é a soma exata do que está gravado |
| RN06 | O CPF do arrendante precisa ser válido (dígitos verificadores) e é gravado como 000.000.000-00 |
| RN07 | A competência de um lançamento precisa estar dentro da vigência do contrato |

Além disso, um contrato não pode ter dois valores lançados para o mesmo mês.

## Tecnologias

| Camada | Tecnologia |
| --- | --- |
| Linguagem | Python 3.12 ou superior |
| Framework web | Django 5 (Models, Class-Based Views, Templates, autenticação nativa) |
| Banco de dados | PostgreSQL (driver psycopg 3) |
| Interface | Templates HTML com Bootstrap 5 |
| Configuração | Variáveis de ambiente em `.env` (python-dotenv) |
| Produção | Render (gunicorn + whitenoise + PostgreSQL) |

## Matriz de rastreabilidade

| RF | Caso de uso | App | Model | View | Template | URL | Doc |
| --- | --- | --- | --- | --- | --- | --- | --- |
| RF01 Autenticar usuário | Pré-condição | django.contrib.auth | User | LoginView / LogoutView | registration/login.html | `/login/`, `/logout/` | [autenticacao.md](docs/autenticacao.md) |
| RF02 Cadastrar contrato | UC01 | contratos | Contrato | ContratoCreateView | contrato_form.html | `/contratos/novo/` | [cadastro_contrato.md](docs/cadastro_contrato.md) |
| RF03 Lançar valor | UC01 | contratos | Lancamento | LancamentoCreateView | lancamento_form.html | `/contratos/<pk>/lancamentos/novo/` | [lancamento_valor.md](docs/lancamento_valor.md) |
| RF04 Consultar e filtrar contratos | UC02 | contratos | Contrato | ContratoListView | contrato_list.html | `/contratos/` | [listagem_contrato.md](docs/listagem_contrato.md) |
| RF05 Detalhar contrato com valores e total | UC02 | contratos | Contrato, Lancamento | ContratoDetailView | contrato_detail.html | `/contratos/<pk>/` | [detalhe_contrato.md](docs/detalhe_contrato.md) |

## Estrutura do projeto

```
geolease/
├── config/                 # settings.py, urls.py, wsgi.py
├── contratos/              # app principal
│   ├── migrations/         # criação das tabelas no PostgreSQL
│   ├── models.py           # Contrato, Lancamento (persistência)
│   ├── forms.py            # ContratoForm, LancamentoForm
│   ├── validadores.py      # validação e formatação do CPF
│   ├── servicos.py         # filtrar_contratos, resumo_financeiro (estruturas de dados)
│   ├── views.py            # views com tratamento de exceções
│   ├── urls.py
│   ├── admin.py
│   └── tests.py            # 22 testes dos critérios de aceitação e regras
├── docs/                   # um arquivo por requisito funcional (coluna "Doc" da matriz)
├── templates/              # base.html, 404.html, 500.html, registration/, contratos/
├── build.sh                # build do deploy no Render
├── requirements.txt
└── .env.example            # modelo do arquivo .env
```

## Requisitos de implementação

| Requisito | Onde está |
| --- | --- |
| Estrutura de dados | `contratos/servicos.py` (QuerySet filtrado, lista de lançamentos e dicionário de resumo) e `contratos/validadores.py` (lista de dígitos do CPF), com docstrings que explicam o motivo da escolha e o papel de cada estrutura |
| Classes | Models `Contrato` e `Lancamento`, Forms e Class-Based Views |
| Persistência | ORM do Django sobre PostgreSQL, com migrações |
| Modularização | App `contratos` separado em models, forms, validadores, servicos, views, urls, admin e templates |
| Tratamento de exceções | `ValidationError` (datas, valor, CPF e competência), `IntegrityError` (código ou competência repetidos) e `Http404` (contrato inexistente), com docstrings que explicam como cada uma é ativada e tratada (`models.py`, `validadores.py` e `views.py`) |
| Interface | `templates/` |

## Como rodar localmente

Pré-requisitos: Python 3.10 ou mais novo, PostgreSQL e Git.

1. **Clonar o repositório**

   ```bash
   git clone https://github.com/joaobezerra123-tech/geolease.git
   cd geolease
   ```

2. **Criar o banco** no pgAdmin ou no `psql`:

   ```sql
   CREATE DATABASE geolease;
   ```

3. **Criar e ativar o ambiente virtual e instalar as dependências**

   Windows (PowerShell):

   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

   Linux / macOS:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

4. **Configurar o `.env`**: copie `.env.example` para `.env` e preencha a senha do PostgreSQL e uma `DJANGO_SECRET_KEY`. Para gerar a chave:

   ```bash
   python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
   ```

5. **Criar as tabelas e o usuário de login**

   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   ```

6. **Rodar os testes**

   ```bash
   python manage.py test
   ```

   Resultado esperado: `Ran 22 tests ... OK`. O usuário do banco precisa ter permissão para criar bancos (`CREATEDB`), porque o Django cria um banco temporário de teste.

7. **Subir o servidor**

   ```bash
   python manage.py runserver
   ```

   Acesse http://127.0.0.1:8000 e entre com o usuário criado no passo 5. O painel administrativo fica em http://127.0.0.1:8000/admin/.

## Deploy no Render

O sistema em produção roda no Render, com um Web Service e um banco PostgreSQL.

- **Build Command:** `bash build.sh` (instala dependências, coleta os arquivos estáticos, aplica as migrações e cria o superusuário)
- **Start Command:** `gunicorn config.wsgi:application`

Variáveis de ambiente do Web Service:

| Variável | Valor |
| --- | --- |
| `DATABASE_URL` | Internal Database URL do PostgreSQL do Render |
| `DJANGO_SECRET_KEY` | chave longa e aleatória |
| `DJANGO_DEBUG` | `False` |
| `DJANGO_ALLOWED_HOSTS` | `geolease.onrender.com` |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | `https://geolease.onrender.com` |
| `DJANGO_SUPERUSER_USERNAME` / `_PASSWORD` / `_EMAIL` | usuário de login criado no build |
| `PYTHON_VERSION` | `3.12.7` |

## Histórico

A II Unidade especificou nove casos de uso, com mapa interativo (Leaflet), PostGIS e análise espacial DBSCAN servida por FastAPI. Na III Unidade o escopo foi reduzido aos dois casos de uso acima, e o sistema foi reescrito em Django. O código da II Unidade continua no histórico de commits deste repositório.
