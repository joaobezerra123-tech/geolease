# GeoLease — III Unidade (Programação Avançada / UFRN)

Sistema web em **Django + PostgreSQL** para cadastrar contratos de arrendamento, lançar os valores de cada contrato e consultá-los.

| Caso de uso | O que faz | Telas |
| --- | --- | --- |
| Pré-condição | Login e logout | `/login/` |
| UC01 (independente) | Cadastrar contrato e lançar valor | `/contratos/novo/`, `/contratos/<pk>/lancamentos/novo/` |
| UC02 (dependente) | Consultar contratos, ver valores e total | `/contratos/`, `/contratos/<pk>/` |

## Estrutura

```
geolease/
├── config/            # settings.py, urls.py, wsgi.py
├── contratos/         # app principal
│   ├── models.py      # Contrato, Lancamento (persistência)
│   ├── forms.py       # ContratoForm, LancamentoForm
│   ├── servicos.py    # filtrar_contratos, resumo_financeiro (estruturas de dados)
│   ├── views.py       # ListView, CreateView, DetailView (exceções tratadas)
│   ├── urls.py
│   ├── admin.py
│   └── tests.py       # testes dos critérios de aceitação
├── templates/         # base.html, registration/login.html, contratos/*.html
├── requirements.txt
├── .env.example
└── build.sh           # build do deploy no Render
```

## Como rodar no seu computador

### 1. Criar o banco no PostgreSQL

No pgAdmin (Query Tool) ou no `psql`:

```sql
CREATE DATABASE geolease;
```

Se quiser um usuário só para o projeto:

```sql
CREATE USER geolease_user WITH PASSWORD 'uma-senha';
ALTER DATABASE geolease OWNER TO geolease_user;
ALTER USER geolease_user CREATEDB;  -- necessário para o "manage.py test"
```

### 2. Ambiente virtual e dependências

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

### 3. Arquivo .env

Copie `.env.example` para `.env` e preencha usuário e senha do PostgreSQL.

### 4. Criar as tabelas e o usuário

```bash
python manage.py makemigrations contratos
python manage.py migrate
python manage.py createsuperuser
```

Faça commit da pasta `contratos/migrations/` gerada: o deploy precisa dela.

### 5. Rodar

```bash
python manage.py runserver
```

Abra http://127.0.0.1:8000, entre com o usuário criado e teste o fluxo:
1. **+ Novo contrato**, preencha e salve.
2. No detalhe, clique em **Lançar valor**.
3. Volte à lista e use o filtro.

O painel `/admin/` também mostra os dados gravados.

### 6. Testes automáticos

```bash
python manage.py test
```

## Deploy (link "projeto em produção")

Sugestão: [Render](https://render.com), que tem plano gratuito com PostgreSQL.

1. Suba o código para o GitHub (sem o `.env`).
2. No Render, crie um **PostgreSQL** e copie a *Internal Database URL*.
3. Crie um **Web Service** apontando para o repositório:
   - Build command: `./build.sh`
   - Start command: `gunicorn config.wsgi:application`
4. Em *Environment*, adicione:
   - `DATABASE_URL` = a URL copiada no passo 2
   - `DJANGO_SECRET_KEY` = uma chave longa e aleatória
   - `DJANGO_DEBUG` = `False`
   - `DJANGO_ALLOWED_HOSTS` = `seu-app.onrender.com`
   - `DJANGO_CSRF_TRUSTED_ORIGINS` = `https://seu-app.onrender.com`
5. Depois do deploy, abra o *Shell* do serviço e rode `python manage.py createsuperuser`.
6. Coloque o link no documento de requisitos.

## Onde estão os requisitos de implementação

| Requisito | Arquivo |
| --- | --- |
| Estrutura de dados (com docstrings) | `contratos/servicos.py` |
| Classes | `contratos/models.py`, `forms.py`, `views.py` |
| Persistência | `contratos/models.py` + PostgreSQL |
| Modularização | app `contratos` separado em camadas |
| Tratamento de exceções (com docstrings) | `models.py` (`Contrato.clean`), `views.py` (`form_valid`, `ContratoDetailView`) |
| Interface | `templates/` |
