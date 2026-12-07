# API de Pedidos — Lanchonete com Delivery (Grupo 03)

**Integrantes:**

- Daiany Cristiny Araujo Lopes
- Daniela Silva Rocha
- Fernanda Miranda Brito
- Hudson Carvalho de Sousa
- Manoel Lucas Lopes Reis

## Descrição do problema

Uma lanchonete recebe pedidos por aplicativo e precisa acompanhar o andamento
de cada um. Esta API permite cadastrar, consultar, atualizar e remover pedidos,
filtrar por status e avançar o pedido pelas etapas: recebido, preparo,
a_caminho e entregue. Também é possível cancelar um pedido.

## Endpoints

| Verbo  | Rota                       | Descrição                                  | Status de sucesso |
|--------|----------------------------|--------------------------------------------|-------------------|
| GET    | /api/pedidos/              | Lista os pedidos (aceita ?status=)         | 200               |
| POST   | /api/pedidos/              | Cria um pedido                             | 201               |
| GET    | /api/pedidos/{id}/         | Detalha um pedido                          | 200               |
| PUT    | /api/pedidos/{id}/         | Substitui um pedido                        | 200               |
| PATCH  | /api/pedidos/{id}/         | Altera parcialmente um pedido              | 200               |
| DELETE | /api/pedidos/{id}/         | Remove um pedido                           | 204               |
| POST   | /api/pedidos/{id}/avancar/ | Avança o pedido para o próximo status      | 200               |
| GET    | /api/pedidos/resumo/       | Mostra a quantidade de pedidos por status  | 200               |

**Erros:** 400 para dados inválidos (e ao avançar um pedido entregue ou cancelado),
404 para id inexistente, 405 para verbo não permitido e 409 quando o status do
pedido muda durante o avanço.

## Instalação e execução

Guia de instalação e execução do projeto Django + Django REST Framework.

## Pré-requisitos

Antes de começar, verifique se as ferramentas abaixo estão instaladas no seu computador:

- **Python 3.10 a 3.14** (faixa oficialmente suportada pelo Django 5.2.19 e compatível com Django REST Framework 3.18.3)
- **pip** (gerenciador de pacotes do Python, normalmente instalado junto com o Python)
- **Git** (para clonar o repositório e versionar o código)

Não é necessário instalar Docker, WSL ou ferramentas extras para executar o projeto no Windows ou no Linux.

### Como verificar as versões instaladas

**Linux (Bash):**

```bash
python3 --version
python3 -m pip --version
git --version
```

- `python3 --version`: confirma que o Python 3 está instalado e exibe a versão ativa.
- `python3 -m pip --version`: confirma que o `pip` está disponível para esse interpretador.
- `git --version`: confirma que o Git está instalado e acessível no terminal.

**Windows (PowerShell):**

```powershell
py --version
py -m pip --version
git --version
```

- `py --version`: usa o launcher oficial do Python no Windows para exibir a versão instalada.
- `py -m pip --version`: confirma que o `pip` está disponível.
- `git --version`: confirma que o Git está instalado.

> **Se o comando `py` não for encontrado no Windows:** substitua `py` por `python` nos comandos acima (`python --version` e `python -m pip --version`).

---

## Passo a passo para instalação e execução

> **Atenção:** após clonar o repositório, **não** execute novamente `django-admin startproject` nem `python manage.py startapp`. A estrutura do projeto (`config/`) e do aplicativo (`pedidos/`) já está criada na base.

### 1. Clonar o repositório e acessar a pasta do projeto

O clone por SSH exige uma chave SSH cadastrada na sua conta do GitHub; caso não utilize SSH, use a URL HTTPS como alternativa (`https://github.com/ManoelReisDev/trilhas-gt3-pedidos.git`).

**Linux (Bash):**

```bash
git clone git@github.com:ManoelReisDev/trilhas-gt3-pedidos.git
cd trilhas-gt3-pedidos
```

**Windows (PowerShell):**

```powershell
git clone git@github.com:ManoelReisDev/trilhas-gt3-pedidos.git
cd trilhas-gt3-pedidos
```

- `git clone`: baixa uma cópia local do projeto.
- `cd`: entra na pasta raiz do repositório (onde ficam `manage.py` e `requirements.txt`).

---

### 2. Criar e ativar o ambiente virtual (`venv/`)

O ambiente virtual (`venv/`) cria uma instalação isolada do Python dentro da pasta do projeto. Ele evita conflitos de versões entre bibliotecas deste projeto e outros programas do seu computador, garantindo que todos no grupo usem exatamente as mesmas versões de Django e DRF.

**Linux (Bash):**

```bash
python3 -m venv venv
source venv/bin/activate
```

- `python3 -m venv venv`: cria a pasta `venv/` com um ambiente Python isolado.
- `source venv/bin/activate`: ativa o ambiente virtual no terminal atual. Quando ativo, o prefixo `(venv)` aparece no início da linha do terminal.

**Windows (PowerShell):**

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
```

- `py -m venv venv`: cria o ambiente virtual na pasta `venv/` (se `py` não estiver disponível, use `python -m venv venv`).
- `.\venv\Scripts\Activate.ps1`: ativa o ambiente virtual no PowerShell. Quando ativo, `(venv)` aparece no início do prompt.

**Alternativa no Windows (Prompt de Comando / CMD):**

Se preferir usar o Prompt de Comando clássico (`cmd.exe`) em vez do PowerShell:

```bat
py -m venv venv
venv\Scripts\activate.bat
```

> **Se o PowerShell bloquear a execução de `Activate.ps1`:** por segurança, alguns computadores Windows restringem a execução de scripts `.ps1`. Você **não** precisa alterar a política de execução do sistema — basta executar os comandos dos passos 3 e 4 chamando diretamente o interpretador `.\venv\Scripts\python.exe`, como mostrado na seção de fallback abaixo.

---

### 3. Instalar as dependências do projeto

Com o ambiente virtual ativado, instale as bibliotecas listadas em `requirements.txt` (`Django==5.2.19`, `djangorestframework==3.18.3` e suas dependências transitivas, incluindo `tzdata` no Windows):

**Linux (Bash) — com `venv` ativado:**

```bash
python -m pip install -r requirements.txt
```

**Windows (PowerShell) — com `venv` ativado:**

```powershell
python -m pip install -r requirements.txt
```

- `python -m pip install -r requirements.txt`: garante que o `pip` usado seja o do ambiente virtual ativo e instala exatamente as versões definidas para o projeto.

---

### 4. Verificar o projeto, aplicar migrations e iniciar o servidor

Com o ambiente virtual ativado, execute os comandos abaixo em sequência:

**Linux (Bash) — com `venv` ativado:**

```bash
python manage.py check
python manage.py migrate
python manage.py runserver
```

**Windows (PowerShell) — com `venv` ativado:**

```powershell
python manage.py check
python manage.py migrate
python manage.py runserver
```

O que cada comando faz:

- `python manage.py check`: valida as configurações do Django (`settings.py`, apps registrados e rotas) sem iniciar o servidor. Deve finalizar sem erros (`System check identified no issues`).
- `python manage.py migrate`: aplica as migrations iniciais do Django e cria o banco de dados local `db.sqlite3` (que é ignorado pelo Git).
- `python manage.py runserver`: inicia o servidor local de desenvolvimento para testar a aplicação no navegador.

---

### Fallback no Windows (PowerShell) sem ativar `Activate.ps1`

Caso o PowerShell exiba erro de política de execução ao tentar rodar `.\venv\Scripts\Activate.ps1`, execute todas as etapas usando diretamente o caminho do interpretador do ambiente virtual (`.\venv\Scripts\python.exe`):

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe manage.py check
.\venv\Scripts\python.exe manage.py migrate
.\venv\Scripts\python.exe manage.py runserver
```

Essa abordagem usa exatamente o mesmo ambiente virtual `venv/` sem precisar alterar configurações de segurança do Windows.

---

## Como testar a base no navegador e encerrar o servidor

Com o servidor rodando, o projeto fica disponível no endereço local:

- **Endereço base:** `http://127.0.0.1:8000/`
- **Painel administrativo (disponível na base):** `http://127.0.0.1:8000/admin/`

O que esperar nesta etapa inicial:

- Acessar `http://127.0.0.1:8000/admin/` deve abrir a tela de login do Django Admin.
- Acessar a raiz `http://127.0.0.1:8000/` pode retornar **HTTP 404 (Page not found)** porque nenhuma rota foi configurada para `/` nesta base — isso é esperado e **não significa que o servidor falhou**.
- Os endpoints de negócio da API (como `/api/pedidos/`) ainda **não** estão implementados nesta base inicial e serão adicionados nas próximas etapas pela equipe.

Para **parar o servidor**, pressione `Ctrl+C` no terminal onde o `runserver` está executando.

---

## Como retomar o trabalho em outro dia e desativar o ambiente

Você não precisa clonar o repositório nem criar o `venv/` novamente. Ao abrir um novo terminal:

**Linux (Bash):**

```bash
cd trilhas-gt3-pedidos
source venv/bin/activate
python manage.py runserver
```

**Windows (PowerShell):**

```powershell
cd trilhas-gt3-pedidos
.\venv\Scripts\Activate.ps1
python manage.py runserver
```

**Windows (PowerShell — se `Activate.ps1` estiver bloqueado):**

```powershell
cd trilhas-gt3-pedidos
.\venv\Scripts\python.exe manage.py runserver
```

Quando terminar de trabalhar e quiser **desativar o ambiente virtual** (caso esteja ativado), execute:

```bash
deactivate
```

---

## Solução de problemas comuns

- **Python não encontrado (`python`, `python3` ou `py` não reconhecido):**
  - No Linux, instale o Python 3 e o módulo de ambiente virtual da sua distribuição (por exemplo, `python3` e `python3-venv`).
  - No Windows, instale o Python a partir de `python.org` marcando a opção **"Add python.exe to PATH"** durante a instalação e abra um novo terminal. Se `py` não funcionar, tente `python`.
- **Dependências ausentes (`ModuleNotFoundError: No module named 'django'` ou `'rest_framework'`):**
  - Com o ambiente virtual ativado, rode novamente `python -m pip install -r requirements.txt`. No PowerShell sem ativação do ambiente virtual, use explicitamente `.\venv\Scripts\python.exe -m pip install -r requirements.txt`.
- **Ambiente virtual não ativado:**
  - Verifique se `(venv)` aparece no início do prompt do terminal. Se não aparecer, rode `source venv/bin/activate` (Linux), `.\venv\Scripts\Activate.ps1` (PowerShell) ou use diretamente `.\venv\Scripts\python.exe` no Windows.
- **Porta 8000 já está em uso (`Error: That port is already in use`):**
  - Feche outro terminal que já esteja executando `runserver`, ou inicie o servidor em outra porta, por exemplo:
    - Com ambiente ativado: `python manage.py runserver 8001`
    - Fallback PowerShell: `.\venv\Scripts\python.exe manage.py runserver 8001`

---

## Exemplos de requisição e resposta

Todos os exemplos usam o servidor local (`http://127.0.0.1:8000`). Os prints foram feitos no Thunder Client.

### GET /api/pedidos/

Lista paginada. Sem pedidos cadastrados, a resposta (200 OK) é:

```json
{
  "count": 0,
  "next": null,
  "previous": null,
  "results": []
}
```

![GET /api/pedidos/ retornando 200 OK](/trilhas-gt3-pedidos/pedidos/docs/get-lista-vazia.png)

### POST /api/pedidos/

Cria um pedido. O status começa sempre como `recebido`.

Requisição:

```json
{
  "cliente_nome": "Ana",
  "endereco": "Rua das Flores, 100",
  "descricao": "X-Burger e refrigerante",
  "valor_total": "25.50"
}
```

Resposta (201 Created):

```json
{
  "id": 1,
  "cliente_nome": "Ana",
  "endereco": "Rua das Flores, 100",
  "descricao": "X-Burger e refrigerante",
  "valor_total": "25.50",
  "status": "recebido",
  "status_display": "Recebido",
  "criado_em": "2026-12-03T23:24:34.832224-03:00"
}
```

![POST /api/pedidos/ retornando 201 Created](/trilhas-gt3-pedidos/pedidos/docs/post-pedido.png)

Outro exemplo, com outro cliente:

Requisição:

```json
{
  "cliente_nome": "Beatriz Souza",
  "endereco": "Avenida Central, 250",
  "descricao": "Pizza média e suco",
  "valor_total": "48.90"
}
```

Resposta (201 Created):

```json
{
  "id": 3,
  "cliente_nome": "Beatriz Souza",
  "endereco": "Avenida Central, 250",
  "descricao": "Pizza média e suco",
  "valor_total": "48.90",
  "status": "recebido",
  "status_display": "Recebido",
  "criado_em": "2026-12-04T09:40:12.514203-03:00"
}
```

![POST /api/pedidos/ criando o pedido da Beatriz](/trilhas-gt3-pedidos/pedidos/docs/post-pedido-2.png)

### GET /api/pedidos/?status=recebido

Filtra a listagem pelo status. Resposta (200 OK), abreviada: `results` traz os 3 pedidos, aqui aparece só o primeiro.

```json
{
  "count": 3,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 3,
      "cliente_nome": "Beatriz Souza",
      "endereco": "Avenida Central, 250",
      "descricao": "Pizza média e suco",
      "valor_total": "48.90",
      "status": "recebido",
      "status_display": "Recebido",
      "criado_em": "2026-12-04T09:40:12.514203-03:00"
    }
  ]
}
```

![GET /api/pedidos/?status=recebido retornando 200 OK](/trilhas-gt3-pedidos/pedidos/docs/get-filtro-status.png)

### GET /api/pedidos/{id}/

Detalha um pedido. Resposta (200 OK) para `/api/pedidos/1/`:

```json
{
  "id": 1,
  "cliente_nome": "Ana",
  "endereco": "Rua das Flores, 100",
  "descricao": "X-Burger e refrigerante",
  "valor_total": "25.50",
  "status": "recebido",
  "status_display": "Recebido",
  "criado_em": "2026-12-03T23:24:34.832224-03:00"
}
```

![GET /api/pedidos/1/ retornando 200 OK](/trilhas-gt3-pedidos/pedidos/docs/get-detalhe.png)

### PUT /api/pedidos/{id}/

Substitui o pedido inteiro, então todos os campos são enviados.

Requisição para `/api/pedidos/1/`:

```json
{
  "cliente_nome": "Ana Paula",
  "endereco": "Rua das Flores, 100",
  "descricao": "X-Burger sem cebola",
  "valor_total": "27.00"
}
```

Resposta (200 OK):

```json
{
  "id": 1,
  "cliente_nome": "Ana Paula",
  "endereco": "Rua das Flores, 100",
  "descricao": "X-Burger sem cebola",
  "valor_total": "27.00",
  "status": "recebido",
  "status_display": "Recebido",
  "criado_em": "2026-12-03T23:24:34.832224-03:00"
}
```

![PUT /api/pedidos/1/ retornando 200 OK](/trilhas-gt3-pedidos/pedidos/docs/put-pedido.png)

### POST /api/pedidos/{id}/avancar/

Avança o pedido para o próximo status, na ordem: `recebido`, `preparo`, `a_caminho`, `entregue`. Não precisa de corpo.

Resposta (200 OK) para `/api/pedidos/1/avancar/`:

```json
{
  "id": 1,
  "cliente_nome": "Ana Paula",
  "endereco": "Rua das Flores, 100",
  "descricao": "X-Burger sem cebola",
  "valor_total": "27.00",
  "status": "preparo",
  "status_display": "Em preparo",
  "criado_em": "2026-12-03T23:24:34.832224-03:00"
}
```

![POST /api/pedidos/1/avancar/ retornando 200 OK](/trilhas-gt3-pedidos/pedidos/docs/avancar-erro-400.png)

### PATCH /api/pedidos/{id}/

Altera só os campos enviados. O cancelamento de um pedido é feito assim, mudando o status para `cancelado`.

Requisição para `/api/pedidos/3/`:

```json
{
  "status": "cancelado"
}
```

Resposta (200 OK):

```json
{
  "id": 3,
  "cliente_nome": "Beatriz Souza",
  "endereco": "Avenida Central, 250",
  "descricao": "Pizza média e suco",
  "valor_total": "48.90",
  "status": "cancelado",
  "status_display": "Cancelado",
  "criado_em": "2026-12-04T09:40:12.514203-03:00"
}
```

![PATCH /api/pedidos/3/ cancelando o pedido](/trilhas-gt3-pedidos/pedidos/docs/patch-cancelar.png)

### POST /api/pedidos/{id}/avancar/ em pedido cancelado ou entregue

Pedidos entregues ou cancelados não avançam. Resposta (400 Bad Request) para `/api/pedidos/3/avancar/`:

```json
{
  "erro": "Pedidos entregues ou cancelados não podem avançar."
}
```

![POST /api/pedidos/3/avancar/ retornando 400 Bad Request](/trilhas-gt3-pedidos/pedidos/docs/avancar-erro-400.png)

### GET /api/pedidos/resumo/

Mostra a quantidade de pedidos por status. Resposta (200 OK):

```json
{
  "total": 3,
  "recebidos": 1,
  "em_preparo": 1,
  "a_caminho": 0,
  "entregues": 0,
  "cancelados": 1
}
```

![GET /api/pedidos/resumo/ retornando 200 OK](/trilhas-gt3-pedidos/pedidos/docs/resumo.png)

### DELETE /api/pedidos/{id}/

Remove o pedido. Para `/api/pedidos/2/`, a resposta é 204 No Content, sem corpo.

![DELETE /api/pedidos/2/ retornando 204 No Content](/trilhas-gt3-pedidos/pedidos/docs/delete-pedido.png)

## Exemplos de erro

### 400: endereço com menos de 10 caracteres

Requisição para `POST /api/pedidos/`:

```json
{
  "cliente_nome": "Carlos Lima",
  "endereco": "Rua A",
  "descricao": "Pastel",
  "valor_total": "10.00"
}
```

Resposta (400 Bad Request):

```json
{
  "endereco": [
    "O endereço deve ter pelo menos 10 caracteres."
  ]
}
```

![POST com endereço curto retornando 400](/trilhas-gt3-pedidos/pedidos/docs/erro-endereco-400.png)

### 400: valor total igual a zero

Requisição para `POST /api/pedidos/`:

```json
{
  "cliente_nome": "Carlos Lima",
  "endereco": "Rua das Palmeiras, 45",
  "descricao": "Pastel",
  "valor_total": "0"
}
```

Resposta (400 Bad Request):

```json
{
  "valor_total": [
    "O valor total deve ser maior que zero."
  ]
}
```

![POST com valor zero retornando 400](/trilhas-gt3-pedidos/pedidos/docs/erro-valor-400.png)

### 404: pedido inexistente

`GET /api/pedidos/9999/`. Resposta (404 Not Found):

```json
{
  "detail": "No Pedido matches the given query."
}
```

![GET /api/pedidos/9999/ retornando 404 Not Found](/trilhas-gt3-pedidos/pedidos/docs/erro-404.png)

### 405: verbo não permitido

`DELETE /api/pedidos/resumo/`. O resumo só aceita GET. Resposta: 405 Method Not Allowed.

![DELETE /api/pedidos/resumo/ retornando 405 Method Not Allowed](/trilhas-gt3-pedidos/pedidos/docs/erro-405.png)