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

## Prints dos testes

### Criando um pedido (POST /api/pedidos/)

![POST /api/pedidos/ retornando 201 Created](aqui vou colocar os pngs amanhã)

---

## Observação sobre validação multiplataforma

As instruções para Windows (PowerShell e CMD) seguem as convenções oficiais do Python e do Django, porém a execução nativa em sistema operacional Windows ainda não foi testada neste ambiente.
