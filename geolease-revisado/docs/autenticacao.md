# RF01 — Autenticar usuário

| Item | Valor |
| --- | --- |
| Caso de uso | Pré-condição do UC01 e do UC02 |
| Estória | EU01 |
| Regra | RN01: só usuários autenticados cadastram ou consultam |
| App | `django.contrib.auth` (nativo do Django) |
| Views | `LoginView`, `LogoutView` |
| Template | `templates/registration/login.html` |
| URLs | `/login/`, `/logout/` |

## Como funciona

1. O usuário abre qualquer página do sistema.
2. Se não estiver logado, o `LoginRequiredMixin` das views o redireciona para `/login/`.
3. Ele informa usuário e senha e clica em **Entrar**.
4. Com credenciais válidas, vai para a lista de contratos (`LOGIN_REDIRECT_URL`).
5. O botão **Sair** envia um POST para `/logout/` e volta para o login.

## Erros tratados

| Situação | O que o sistema faz |
| --- | --- |
| Usuário ou senha errados | Mostra "Usuário ou senha inválidos." e não libera o acesso |
| Acesso a uma página sem login | Redireciona para `/login/?next=<página>` e volta para ela depois do login |

## Como criar usuários

- Localmente: `python manage.py createsuperuser`.
- Em produção: o `build.sh` cria o superusuário a partir das variáveis `DJANGO_SUPERUSER_*`; outros usuários são criados em `/admin/` → Usuários.

## Testes

`AutenticacaoTeste` em `contratos/tests.py`.
