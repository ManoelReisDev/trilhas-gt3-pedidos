# API de Pedidos — Lanchonete com Delivery (Grupo 03)

**Integrantes:**

- Daiany Cristiny Araujo Lopes
- Daniela Silva Rocha
- Fernanda Miranda Brito
- Hudson Carvalho de Sousa
- Manoel Lucas Lopes Reis

## Descrição do problema

Uma lanchonete recebe pedidos por aplicativo e precisa acompanhar o andamento
de cada um. Esta API cadastra clientes e produtos, registra pedidos com seus
itens, permite filtrar pedidos por status e por cliente e avançar o pedido
pelas etapas: recebido, preparo, a_caminho e entregue. Também é possível
cancelar um pedido.

## Modelagem do banco de dados

### Diagrama ER

```mermaid
erDiagram
    CLIENTE ||--o{ PEDIDO : "faz"
    PEDIDO ||--o{ ITEM_PEDIDO : "contém"
    PRODUTO ||--o{ ITEM_PEDIDO : "aparece em"

    CLIENTE {
        int id PK
        string nome
        string telefone UK
        string email
        string endereco_padrao
    }
    PRODUTO {
        int id PK
        string nome
        text descricao
        decimal preco
        string categoria
        boolean disponivel
    }
    PEDIDO {
        int id PK
        int cliente_id FK
        string endereco
        text descricao
        decimal valor_total
        string status
        datetime criado_em
    }
    ITEM_PEDIDO {
        int id PK
        int pedido_id FK
        int produto_id FK
        int quantidade
        decimal preco_unitario
        decimal desconto
        string observacao
    }
```

### Entidades

**Cliente** (ordenado por `nome`)

| Campo           | Tipo               | Regras                                            |
|-----------------|--------------------|---------------------------------------------------|
| nome            | CharField(120)     | mínimo de 3 caracteres                            |
| telefone        | CharField(15)      | único (`unique=True`); 10 ou 11 dígitos           |
| email           | EmailField         | opcional                                          |
| endereco_padrao | CharField(200)     | mínimo de 10 caracteres                           |

**Produto** (ordenado por `nome`)

| Campo      | Tipo                | Regras                                                  |
|------------|---------------------|---------------------------------------------------------|
| nome       | CharField(100)      |                                                         |
| descricao  | TextField           |                                                         |
| preco      | DecimalField(8,2)   | maior que zero (mínimo 0,01)                            |
| categoria  | CharField(20)       | escolhas: lanche, bebida, sobremesa, porcao             |
| disponivel | BooleanField        | padrão `True`; produto indisponível não entra em pedido |

**ItemPedido** (ordenado por `id`)

| Campo          | Tipo                     | Regras                                                              |
|----------------|--------------------------|---------------------------------------------------------------------|
| quantidade     | PositiveIntegerField     | mínimo de 1                                                         |
| preco_unitario | DecimalField(8,2)        | se não for enviado, copia o preço do produto                        |
| desconto       | DecimalField(8,2)        | padrão 0.00; entre zero e quantidade × preço                        |
| observacao     | CharField(200)           | opcional                                                            |

Restrição de unicidade: `UniqueConstraint(pedido, produto)`, chamada `unico_produto_por_pedido`, impede o mesmo produto duas vezes no mesmo pedido. Na API, cada item também devolve um `subtotal` calculado (quantidade × preço − desconto), que não é uma coluna do banco.

### Relacionamentos e `on_delete`

| Relacionamento       | Tipo                  | Campo               | `on_delete` | `related_name` | Motivo                                                                                              |
|----------------------|-----------------------|---------------------|-------------|----------------|-----------------------------------------------------------------------------------------------------|
| Pedido → Cliente     | 1:N                   | `Pedido.cliente`    | `PROTECT`   | `pedidos`      | Um cliente que já fez pedidos não pode ser apagado, para não perder o histórico. A API devolve 409. |
| ItemPedido → Pedido  | 1:N                   | `ItemPedido.pedido` | `CASCADE`   | `itens`        | Um item não existe sem o seu pedido. Ao apagar o pedido, os itens são apagados junto.               |
| ItemPedido → Produto | 1:N                   | `ItemPedido.produto`| `PROTECT`   | `itens_pedido` | Um produto que já foi vendido não pode ser apagado, para preservar o histórico. A API devolve 409.  |
| Pedido ↔ Produto     | N:N com `through`     | `Pedido.produtos`   | não se aplica | `pedidos`    | A tabela intermediária `ItemPedido` guarda dados da relação: quantidade, preço, desconto e observação. |

### Prints do DBeaver

Tabelas criadas no banco `lanchonete` após o `python manage.py migrate`:

![Tabelas no DBeaver](pedidos/docs/dbeaver-tabelas.png)

Diagrama ER gerado pelo DBeaver (*View Diagram*):

![Diagrama ER no DBeaver](pedidos/docs/dbeaver-diagrama.png)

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

Guia de instalação e execução do projeto Django + Django REST Framework com banco de dados **MySQL 8.0** rodando em container Docker e a aplicação Django executando localmente no host.

## Pré-requisitos

Antes de começar, verifique se as ferramentas abaixo estão instaladas no seu computador:

- **Docker e Docker Compose**:
  - **Linux:** Docker Engine + plugin `docker compose` em execução.
  - **Windows:** Docker Desktop com backend **WSL 2** ativo e em execução.
- **Python 3.10 a 3.14** (faixa oficialmente suportada pelo Django 5.2.19 e compatível com Django REST Framework 3.18.3)
- **pip** (gerenciador de pacotes do Python, normalmente instalado junto com o Python)
- **Git** (para clonar o repositório e versionar o código)
- **Dependências nativas para o driver `mysqlclient` (apenas no Linux):** antes de rodar `pip install -r requirements.txt`, instale os pacotes de desenvolvimento C do cliente MySQL:
  - **Debian / Ubuntu:**
    ```bash
    sudo apt install -y python3-dev default-libmysqlclient-dev build-essential pkg-config
    ```
  - **Fedora:**
    ```bash
    sudo dnf install -y python3-devel mysql-devel gcc pkgconf-pkg-config
    ```
  - **Windows:** o pacote `mysqlclient==2.3.2` possui *wheels* pré-compiladas no PyPI (Python 3.10–3.14). Caso não exista *wheel* compatível com uma versão específica do Python na sua máquina, crie o ambiente virtual com Python 3.13.

### Como verificar as versões instaladas

**Linux (Bash):**

```bash
docker --version
docker compose version
python3 --version
python3 -m pip --version
git --version
```

- `docker --version` e `docker compose version`: confirmam que o Docker e o plugin Compose estão disponíveis.
- `python3 --version`: confirma que o Python 3 está instalado e exibe a versão ativa.
- `python3 -m pip --version`: confirma que o `pip` está disponível para esse interpretador.
- `git --version`: confirma que o Git está instalado e acessível no terminal.

**Windows (PowerShell):**

```powershell
docker --version
docker compose version
py --version
py -m pip --version
git --version
```

- `docker --version` e `docker compose version`: confirmam que o Docker Desktop e o Compose estão acessíveis no terminal.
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
- `cd`: entra na pasta raiz do repositório (onde ficam `manage.py`, `docker-compose.yml` e `requirements.txt`).

---

### 2. Configurar as variáveis de ambiente (`.env`)

Um único arquivo `.env` na raiz alimenta o container MySQL (`MYSQL_*`) e a aplicação Django via `python-dotenv` (`DB_*`). Crie o arquivo a partir do modelo versionado:

**Linux (Bash):**

```bash
cp .env.example .env
```

**Windows (PowerShell):**

```powershell
Copy-Item .env.example .env
```

Em seguida, abra o `.env` e ajuste os valores conforme as regras abaixo (especialmente as senhas locais antes de subir o MySQL pela primeira vez):

- **Troque as senhas fictícias:** defina senhas próprias para `MYSQL_ROOT_PASSWORD`, `MYSQL_PASSWORD` e `DB_PASSWORD`.
- **Mantenha os pares equivalentes idênticos:**
  - `MYSQL_DATABASE` = `DB_NAME` (padrão: `lanchonete`; evite `_` no nome do banco)
  - `MYSQL_USER` = `DB_USER` (padrão: `lanchonete_app`; **nunca** use `root` em `DB_USER`)
  - `MYSQL_PASSWORD` = `DB_PASSWORD`
  - `MYSQL_PORT` = `DB_PORT` (padrão: `3306`; se a porta estiver ocupada, altere ambas para outra livre, como `3307`)
- **Mantenha `DB_HOST=127.0.0.1`:** como o Django roda no host e o MySQL roda no container com porta publicada localmente, usar `127.0.0.1` força conexão TCP/IP (enquanto `localhost` tenta socket Unix local).

> O arquivo `.env` está listado no `.gitignore` e nunca deve ser versionado.

---

### 3. Subir o banco MySQL com Docker Compose

Com o Docker em execução e o `.env` configurado, inicie o container do MySQL em segundo plano e aguarde o *healthcheck* ficar saudável:

**Linux (Bash) e Windows (PowerShell):**

```bash
docker compose up -d
docker compose ps
```

O que cada comando faz:

- `docker compose up -d`: baixa a imagem `mysql:8.0` (na primeira execução), cria o volume persistente `mysql_dados`, configura `utf8mb4` (`utf8mb4_0900_ai_ci`), publica a porta `3306` apenas em `127.0.0.1` e executa `docker/mysql/init/01-privilegios-teste.sh` para conceder ao usuário de aplicação permissão sobre o banco de testes isolado (`test_<MYSQL_DATABASE>`).
- `docker compose ps`: exibe o estado do serviço `db`. Aguarde até a coluna `STATUS` indicar `healthy` antes de executar os comandos do Django.

---

### 4. Criar e ativar o ambiente virtual (`venv/`)

O ambiente virtual (`venv/`) cria uma instalação isolada do Python dentro da pasta do projeto. Ele evita conflitos de versões entre bibliotecas deste projeto e outros programas do seu computador, garantindo que todos no grupo usem exatamente as mesmas versões de Django, DRF e `mysqlclient`.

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

> **Se o PowerShell bloquear a execução de `Activate.ps1`:** por segurança, alguns computadores Windows restringem a execução de scripts `.ps1`. Você **não** precisa alterar a política de execução do sistema — basta executar os comandos dos passos 5 e 6 chamando diretamente o interpretador `.\venv\Scripts\python.exe`, como mostrado na seção de fallback abaixo.

---

### 5. Instalar as dependências do projeto

Com o ambiente virtual ativado (e os pacotes nativos do `mysqlclient` já instalados, no Linux), instale as bibliotecas listadas em `requirements.txt` (`Django==5.2.19`, `djangorestframework==3.18.3`, `mysqlclient==2.3.2` e `python-dotenv==1.2.4`):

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

### 6. Verificar o projeto, aplicar migrations, rodar testes e iniciar o servidor

Com o serviço `db` em estado `healthy` e o ambiente virtual ativado, execute os comandos abaixo em sequência:

**Linux (Bash) — com `venv` ativado:**

```bash
python manage.py check
python manage.py migrate
python manage.py test --noinput
python manage.py runserver
```

**Windows (PowerShell) — com `venv` ativado:**

```powershell
python manage.py check
python manage.py migrate
python manage.py test --noinput
python manage.py runserver
```

O que cada comando faz:

- `python manage.py check`: valida o arquivo `.env`, a consistência entre as variáveis `MYSQL_*` e `DB_*`, as configurações do Django (`settings.py`), apps registrados e rotas sem iniciar o servidor (`System check identified no issues`).
- `python manage.py migrate`: aplica as migrations do Django e do app `pedidos` no banco MySQL em execução no container Docker.
- `python manage.py test --noinput`: cria automaticamente o banco temporário `test_<DB_NAME>`, executa a suíte de testes automatizados sobre o MySQL e remove o banco de testes ao final sem afetar os dados de desenvolvimento.
- `python manage.py runserver`: inicia o servidor local de desenvolvimento para testar a aplicação.

*(Opcional)* Para acessar o painel administrativo (`/admin/`), crie um superusuário local antes de iniciar o servidor:

```bash
python manage.py createsuperuser
```

---

### Fallback no Windows (PowerShell) sem ativar `Activate.ps1`

Caso o PowerShell exiba erro de política de execução ao tentar rodar `.\venv\Scripts\Activate.ps1`, execute todas as etapas usando diretamente o caminho do interpretador do ambiente virtual (`.\venv\Scripts\python.exe`):

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe manage.py check
.\venv\Scripts\python.exe manage.py migrate
.\venv\Scripts\python.exe manage.py test --noinput
.\venv\Scripts\python.exe manage.py runserver
```

Essa abordagem usa exatamente o mesmo ambiente virtual `venv/` sem precisar alterar configurações de segurança do Windows.

---

## Conexão com o DBeaver

Com o container `db` em estado `healthy` (`docker compose ps`), crie uma conexão MySQL no DBeaver com os valores do seu `.env`:

| Campo          | Valor (padrão)                                 |
|----------------|------------------------------------------------|
| Host           | 127.0.0.1                                      |
| Porta          | 3306                                           |
| Banco de dados | lanchonete                                     |
| Usuário        | lanchonete_app                                 |
| Senha          | a definida em `MYSQL_PASSWORD` no seu `.env`   |

> Se o DBeaver exibir o erro *Public Key Retrieval is not allowed*, defina a propriedade de driver `allowPublicKeyRetrieval` como `true` e teste a conexão novamente.

![Conexão com o MySQL no DBeaver](pedidos/docs/dbeaver-conexao.png)

## Como testar a aplicação no navegador e encerrar o servidor

Com o servidor rodando, o projeto fica disponível no endereço local:

- **Endereço base:** `http://127.0.0.1:8000/`
- **API de Pedidos:** `http://127.0.0.1:8000/api/pedidos/`
- **Painel administrativo:** `http://127.0.0.1:8000/admin/`

O que esperar ao acessar no navegador:

- Acessar `http://127.0.0.1:8000/api/pedidos/` exibe a interface navegável da API (Django REST Framework).
- Acessar `http://127.0.0.1:8000/admin/` abre a tela de login do Django Admin.
- Acessar a raiz `http://127.0.0.1:8000/` retorna **HTTP 404 (Page not found)** porque nenhuma rota foi configurada para `/` — isso é esperado e **não significa que o servidor falhou**.

Para **parar o servidor**, pressione `Ctrl+C` no terminal onde o `runserver` está executando.

---

## Como retomar o trabalho em outro dia e encerrar os serviços

Você não precisa clonar o repositório, criar o `.env` nem criar o `venv/` novamente. Os dados do MySQL ficam preservados no volume Docker `mysql_dados`. Ao abrir um novo terminal:

**Linux (Bash):**

```bash
cd trilhas-gt3-pedidos
docker compose up -d
docker compose ps
source venv/bin/activate
python manage.py runserver
```

**Windows (PowerShell):**

```powershell
cd trilhas-gt3-pedidos
docker compose up -d
docker compose ps
.\venv\Scripts\Activate.ps1
python manage.py runserver
```

**Windows (PowerShell — se `Activate.ps1` estiver bloqueado):**

```powershell
cd trilhas-gt3-pedidos
docker compose up -d
docker compose ps
.\venv\Scripts\python.exe manage.py runserver
```

Quando terminar de trabalhar:

- Para **desativar o ambiente virtual** (caso esteja ativado), execute:
  ```bash
  deactivate
  ```
- Para **parar o container do MySQL** preservando os dados do banco, execute:
  ```bash
  docker compose stop
  ```
- Para remover o container mantendo o volume `mysql_dados` intacto, use `docker compose down`. **Atenção:** nunca execute `docker compose down -v` se quiser manter os dados locais, pois a flag `-v` **apaga o volume `mysql_dados`** permanentemente.

---

## Solução de problemas comuns

- **Python não encontrado (`python`, `python3` ou `py` não reconhecido):**
  - No Linux, instale o Python 3 e o módulo de ambiente virtual da sua distribuição (por exemplo, `python3` e `python3-venv`).
  - No Windows, instale o Python a partir de `python.org` marcando a opção **"Add python.exe to PATH"** durante a instalação e abra um novo terminal. Se `py` não funcionar, tente `python`.
- **Erro ao compilar/instalar `mysqlclient` no Linux (`pkg-config` ou `mysql.h` não encontrado):**
  - Instale os pacotes nativos de desenvolvimento listados nos pré-requisitos (`python3-dev default-libmysqlclient-dev build-essential pkg-config` no Debian/Ubuntu ou `python3-devel mysql-devel gcc pkgconf-pkg-config` no Fedora) e execute novamente `python -m pip install -r requirements.txt`.
- **Erro `ImproperlyConfigured` ao rodar comandos do Django:**
  - Confirme que o arquivo `.env` existe na raiz, que `DB_NAME`, `DB_USER` e `DB_PASSWORD` não estão vazios, que `DB_USER` não é `root` e que os pares `MYSQL_DATABASE`/`DB_NAME`, `MYSQL_USER`/`DB_USER`, `MYSQL_PASSWORD`/`DB_PASSWORD` e `MYSQL_PORT`/`DB_PORT` possuem exatamente os mesmos valores.
- **Porta `3306` do MySQL já está em uso no host:**
  - Altere **tanto** `MYSQL_PORT` **quanto** `DB_PORT` no `.env` para uma porta disponível (por exemplo, `3307`) e execute `docker compose up -d` para recriar o container com o novo mapeamento.
- **Erro de conexão via socket (`Can't connect to local MySQL server through socket`):**
  - Verifique se `DB_HOST=127.0.0.1` no `.env` (não utilize `localhost`) e se `docker compose ps` mostra o serviço `db` no estado `healthy`.
- **Alteração de `MYSQL_DATABASE` ou `MYSQL_USER` com volume já existente:**
  - O script `docker/mysql/init/01-privilegios-teste.sh` é executado automaticamente pelo MySQL apenas quando o volume `/var/lib/mysql` é criado vazio. Se você alterar usuário ou nome do banco depois da primeira subida, reaplique os privilégios do banco de testes com `docker compose exec db sh /docker-entrypoint-initdb.d/01-privilegios-teste.sh` ou recrie o volume em ambiente descartável (`docker compose down -v && docker compose up -d`).
- **Erro de quebra de linha (`CRLF`) no script de inicialização no Windows:**
  - O arquivo `.gitattributes` garante fim de linha `LF` para `*.sh`. Caso o script tenha sido salvo manualmente com `CRLF`, converta `docker/mysql/init/01-privilegios-teste.sh` para `LF`.
- **Dependências ausentes (`ModuleNotFoundError: No module named 'django'`, `'rest_framework'` ou `'dotenv'`):**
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

![GET /api/pedidos/ retornando 200 OK](pedidos/docs/get-lista-vazia.png)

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

![POST /api/pedidos/ retornando 201 Created](pedidos/docs/post-pedido.png)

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

![POST /api/pedidos/ criando o pedido da Beatriz](pedidos/docs/post-pedido-2.png)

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

![GET /api/pedidos/?status=recebido retornando 200 OK](pedidos/docs/get-filtro-status.png)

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

![GET /api/pedidos/1/ retornando 200 OK](pedidos/docs/get-detalhe.png)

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

![PUT /api/pedidos/1/ retornando 200 OK](pedidos/docs/put-pedido.png)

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

![POST /api/pedidos/1/avancar/ retornando 200 OK](pedidos/docs/avancar-pedido.png)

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

![PATCH /api/pedidos/3/ cancelando o pedido](pedidos/docs/patch-cancelar.png)

### POST /api/pedidos/{id}/avancar/ em pedido cancelado ou entregue

Pedidos entregues ou cancelados não avançam. Resposta (400 Bad Request) para `/api/pedidos/3/avancar/`:

```json
{
  "erro": "Pedidos entregues ou cancelados não podem avançar."
}
```

![POST /api/pedidos/3/avancar/ retornando 400 Bad Request](pedidos/docs/avancar-erro-400.png)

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

![GET /api/pedidos/resumo/ retornando 200 OK](pedidos/docs/resumo.png)

### DELETE /api/pedidos/{id}/

Remove o pedido. Para `/api/pedidos/2/`, a resposta é 204 No Content, sem corpo.

![DELETE /api/pedidos/2/ retornando 204 No Content](pedidos/docs/delete-pedido.png)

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

![POST com endereço curto retornando 400](pedidos/docs/erro-endereco-400.png)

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

![POST com valor zero retornando 400](pedidos/docs/erro-valor-400.png)

### 404: pedido inexistente

`GET /api/pedidos/9999/`. Resposta (404 Not Found):

```json
{
  "detail": "No Pedido matches the given query."
}
```

![GET /api/pedidos/9999/ retornando 404 Not Found](pedidos/docs/erro-404.png)

### 405: verbo não permitido

`DELETE /api/pedidos/resumo/`. O resumo só aceita GET. Resposta: 405 Method Not Allowed.

![DELETE /api/pedidos/resumo/ retornando 405 Method Not Allowed](pedidos/docs/erro-405.png)