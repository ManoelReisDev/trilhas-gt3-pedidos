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

| Verbo  | Rota                         | Descrição                                           | Status de sucesso      |
|--------|------------------------------|-----------------------------------------------------|------------------------|
| GET    | /api/pedidos/                | Lista pedidos (aceita `?status=` e `?cliente=`)     | 200                    |
| POST   | /api/pedidos/                | Cria um pedido (informa o id do cliente)            | 201                    |
| GET    | /api/pedidos/{id}/           | Detalha um pedido                                   | 200                    |
| PUT    | /api/pedidos/{id}/           | Substitui um pedido                                 | 200                    |
| PATCH  | /api/pedidos/{id}/           | Altera parcialmente um pedido                       | 200                    |
| DELETE | /api/pedidos/{id}/           | Remove um pedido (e os seus itens)                  | 204                    |
| POST   | /api/pedidos/{id}/avancar/   | Avança o pedido para o próximo status               | 200                    |
| GET    | /api/pedidos/resumo/         | Mostra a quantidade de pedidos por status           | 200                    |
| GET    | /api/clientes/               | Lista clientes                                      | 200                    |
| POST   | /api/clientes/               | Cria um cliente                                     | 201                    |
| GET    | /api/clientes/{id}/          | Detalha um cliente                                  | 200                    |
| PUT    | /api/clientes/{id}/          | Substitui um cliente                                | 200                    |
| PATCH  | /api/clientes/{id}/          | Altera parcialmente um cliente                      | 200                    |
| DELETE | /api/clientes/{id}/          | Remove um cliente sem pedidos                       | 204 (409 se em uso)    |
| GET    | /api/produtos/               | Lista produtos                                      | 200                    |
| POST   | /api/produtos/               | Cria um produto                                     | 201                    |
| GET    | /api/produtos/{id}/          | Detalha um produto                                  | 200                    |
| PUT    | /api/produtos/{id}/          | Substitui um produto                                | 200                    |
| PATCH  | /api/produtos/{id}/          | Altera parcialmente um produto                      | 200                    |
| DELETE | /api/produtos/{id}/          | Remove um produto que não foi vendido               | 204 (409 se em uso)    |
| GET    | /api/itens-pedido/           | Lista itens de pedido                               | 200                    |
| POST   | /api/itens-pedido/           | Cria um item (informa pedido e produto)             | 201                    |
| GET    | /api/itens-pedido/{id}/      | Detalha um item                                     | 200                    |
| PUT    | /api/itens-pedido/{id}/      | Substitui um item                                   | 200                    |
| PATCH  | /api/itens-pedido/{id}/      | Altera parcialmente um item                         | 200                    |
| DELETE | /api/itens-pedido/{id}/      | Remove um item                                      | 204                    |

As listagens são paginadas (`count`, `next`, `previous` e `results`).

**Erros:**

- **400:** dados inválidos, id de chave estrangeira inexistente (por exemplo, cliente que não existe), filtro `?cliente=` com valor inválido e avanço de pedido entregue ou cancelado.
- **404:** id inexistente.
- **405:** verbo não permitido para a rota.
- **409:** exclusão de cliente com pedidos ou de produto já vendido, e mudança de status do pedido durante o avanço.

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

Todos os exemplos usam o servidor local (`http://127.0.0.1:8000`). Os prints foram feitos no Thunder Client. Os valores de `id` e `criado_em` dependem do banco de cada pessoa.

### POST /api/clientes/

Requisição:

```json
{
  "nome": "Ana Paula Lima",
  "telefone": "98999990001",
  "email": "ana@exemplo.com",
  "endereco_padrao": "Rua das Flores, 100"
}
```

Resposta (201 Created):

```json
{
  "id": 1,
  "nome": "Ana Paula Lima",
  "telefone": "98999990001",
  "email": "ana@exemplo.com",
  "endereco_padrao": "Rua das Flores, 100"
}
```

![POST /api/clientes/ retornando 201 Created](pedidos/docs/post-cliente.png)

### POST /api/produtos/

Requisição:

```json
{
  "nome": "X-Burger",
  "descricao": "Hambúrguer com queijo e salada",
  "preco": "22.50",
  "categoria": "lanche",
  "disponivel": true
}
```

Resposta (201 Created):

```json
{
  "id": 1,
  "nome": "X-Burger",
  "descricao": "Hambúrguer com queijo e salada",
  "preco": "22.50",
  "categoria": "lanche",
  "categoria_display": "Lanche",
  "disponivel": true
}
```

![POST /api/produtos/ retornando 201 Created](pedidos/docs/post-produto.png)

### POST /api/pedidos/ (recurso principal com chave estrangeira)

O pedido é ligado a um cliente pelo campo `cliente` (id). A resposta devolve também `cliente_nome`, lido do relacionamento. O status começa sempre como `recebido`.

Requisição:

```json
{
  "cliente": 1,
  "endereco": "Rua das Flores, 100",
  "descricao": "2 X-Burger sem cebola",
  "valor_total": "45.00"
}
```

Resposta (201 Created):

```json
{
  "id": 1,
  "cliente": 1,
  "cliente_nome": "Ana Paula Lima",
  "endereco": "Rua das Flores, 100",
  "descricao": "2 X-Burger sem cebola",
  "valor_total": "45.00",
  "status": "recebido",
  "status_display": "Recebido",
  "criado_em": "2026-12-14T00:04:35.373562-03:00"
}
```

![POST /api/pedidos/ retornando 201 Created](pedidos/docs/post-pedido-cliente.png)

### POST /api/itens-pedido/

Liga um pedido a um produto. O `preco_unitario` foi omitido, então a API copia o preço do produto, e o `subtotal` é calculado (quantidade × preço − desconto).

Requisição:

```json
{
  "pedido": 1,
  "produto": 1,
  "quantidade": 2,
  "observacao": "sem cebola"
}
```

Resposta (201 Created):

```json
{
  "id": 1,
  "pedido": 1,
  "produto": 1,
  "quantidade": 2,
  "preco_unitario": "22.50",
  "desconto": "0.00",
  "observacao": "sem cebola",
  "subtotal": "45.00"
}
```

![POST /api/itens-pedido/ retornando 201 Created](pedidos/docs/post-item-pedido.png)

### GET /api/pedidos/?cliente=1 (filtro pelo relacionamento)

Lista só os pedidos do cliente informado. Resposta (200 OK):

```json
{
  "count": 1,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "cliente": 1,
      "cliente_nome": "Ana Paula Lima",
      "endereco": "Rua das Flores, 100",
      "descricao": "2 X-Burger sem cebola",
      "valor_total": "45.00",
      "status": "recebido",
      "status_display": "Recebido",
      "criado_em": "2026-12-14T00:04:35.373562-03:00"
    }
  ]
}
```

![GET /api/pedidos/?cliente=1 retornando 200 OK](pedidos/docs/get-pedidos-por-cliente.png)

## Exemplos de erro de relacionamento

### 400: cliente inexistente

`POST /api/pedidos/` com `"cliente": 9999`. Resposta (400 Bad Request):

```json
{
  "cliente": [
    "Cliente com id 9999 não encontrado."
  ]
}
```

![POST com cliente inexistente retornando 400](pedidos/docs/erro-cliente-inexistente-400.png)

### 409: apagar cliente que possui pedidos

`DELETE /api/clientes/1/`. O relacionamento usa `on_delete=PROTECT`. Resposta (409 Conflict):

```json
{
  "erro": "Não é possível excluir este cliente porque ele possui pedidos vinculados."
}
```

![DELETE /api/clientes/1/ retornando 409](pedidos/docs/delete-cliente-409.png)

### 409: apagar produto que já foi vendido

`DELETE /api/produtos/1/`. Resposta (409 Conflict):

```json
{
  "erro": "Não é possível excluir este produto porque ele possui itens de pedidos vinculados."
}
```

![DELETE /api/produtos/1/ retornando 409](pedidos/docs/delete-produto-409.png)