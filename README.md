# Pipeline de Dados: MongoDB e MySQL

Pipeline ETL (Extract, Transform, Load) desenvolvido em Python que extrai dados de produtos de uma API REST, armazena no MongoDB, realiza transformações e carrega os dados tratados no MySQL.

---

## Objetivo

Demonstrar a construção de um pipeline de dados completo integrando duas tecnologias de banco de dados distintas:

- **MongoDB** como camada de armazenamento bruto (NoSQL)
- **MySQL** como camada de armazenamento estruturado (SQL)

Os dados utilizados são registros de vendas de produtos brasileiros, incluindo categorias como livros, eletrônicos, móveis e eletrodomésticos.

---

## Arquitetura do Pipeline

```
┌─────────────────┐
│   API REST      │  https://labdados.com/produtos
│  (9.435 itens)  │
└────────┬────────┘
         │ extract_and_save_data.py
         ▼
┌─────────────────┐
│    MongoDB      │  Banco: db_produtos_new
│  (armazenamento │  Coleção: tb_produtos
│     bruto)      │
└────────┬────────┘
         │ transform_data.py
         ▼
┌─────────────────┐
│  Transformação  │  - Renomeia campos (lat→Latitude, lon→Longitude)
│   com Pandas    │  - Filtra por categoria (livros: 742 registros)
│                 │  - Filtra por data (2021+: 6.574 registros)
│                 │  - Converte formato de datas (DD/MM/YYYY → YYYY-MM-DD)
└────────┬────────┘
         │ Arquivos CSV intermediários
         ▼
┌─────────────────┐
│  Arquivos CSV   │  data/tb_livros.csv
│  (intermediário)│  data/tb_2021_em_diante.csv
└────────┬────────┘
         │ save_data_mysql.py
         ▼
┌─────────────────┐
│     MySQL       │  Banco: dbprodutos
│  (armazenamento │  Tabelas: tb_livros
│   estruturado)  │           tb_produtos_2021_em_diante
└─────────────────┘
```

---

## Estrutura do Projeto

```
pipeline-python-mongo-mysql/
├── data/
│   ├── tb_livros.csv                  # Produtos da categoria livros (742 registros)
│   └── tb_2021_em_diante.csv          # Todos os produtos a partir de 2021 (6.574 registros)
├── scripts/
│   ├── extract_and_save_data.py       # Extração da API e carga no MongoDB
│   ├── transform_data.py              # Transformação e exportação para CSV
│   └── save_data_mysql.py             # Carga dos CSVs no MySQL
├── .env.example                       # Modelo de variáveis de ambiente
├── .gitignore
└── README.md
```

---

## Tecnologias Utilizadas

| Tecnologia       | Uso                                      |
|------------------|------------------------------------------|
| Python 3.12      | Linguagem principal                      |
| MongoDB          | Armazenamento NoSQL dos dados brutos     |
| MySQL            | Armazenamento SQL dos dados tratados     |
| PyMongo          | Driver Python para MongoDB               |
| mysql-connector  | Driver Python para MySQL                 |
| Pandas           | Manipulação e transformação dos dados    |
| python-dotenv    | Gerenciamento de variáveis de ambiente   |
| Requests         | Chamadas HTTP para a API                 |

---

## Como Executar

### 1. Pré-requisitos

- Python 3.12+
- MongoDB rodando localmente (`sudo service mongodb start`)
- MySQL rodando localmente (`sudo service mysql start`)

### 2. Clonar o repositório

```bash
git clone git@github.com:Guilherme-96/pipeline_de_dados-mongodb-e-mysql-.git
cd pipeline_de_dados-mongodb-e-mysql-
```

### 3. Criar e ativar o ambiente virtual

```bash
python3 -m venv venv
source venv/bin/activate
```

### 4. Instalar dependências

```bash
pip install pymongo mysql-connector-python pandas requests python-dotenv
```

### 5. Configurar variáveis de ambiente

```bash
cp .env.example .env
```

Edite o arquivo `.env` com suas credenciais.

### 6. Executar o pipeline

```bash
# Etapa 1 - Extração: API → MongoDB
python scripts/extract_and_save_data.py

# Etapa 2 - Transformação: MongoDB → CSV
python scripts/transform_data.py

# Etapa 3 - Carga: CSV → MySQL
python scripts/save_data_mysql.py
```

---

## Variáveis de Ambiente

Crie um arquivo `.env` na raiz do projeto com base no `.env.example`:

```env
MONGO_URI=mongodb://localhost:27017/
MONGO_DB_NAME=db_produtos_new
MONGO_COLLECTION=tb_produtos

MYSQL_HOST=127.0.0.1
MYSQL_USER=seu_usuario
MYSQL_PASSWORD=sua_senha
MYSQL_DATABASE=dbprodutos
```
