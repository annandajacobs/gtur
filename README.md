# ⛵ GTUR (Projeto Django)

## 📋 Pré-requisitos

Antes de começar, é preciso ter instalado:

- Python **3.14+**
- Node.js / npm (**npm 11.6.1+**)
- PostgreSQL

---

## ⚙️ Setup do projeto

### 1. Clonar o repositório

```bash
git clone https://github.com/annandajacobs/gtur.git
cd gtur
```

---

### 2. Criar e ativar ambiente virtual

```bash
python -m venv .venv
```

#### ▶️ Windows
```bash
.venv\Scripts\activate
```

#### ▶️ Linux / Mac
```bash
source .venv/bin/activate
```

---

### 3. Instalar dependências

```bash
pip install -r requirements.txt
```

---

### 4. Instalar dependências do Tailwind

```bash
python manage.py tailwind install
```

---

### 5. Configurar banco de dados

Crie um banco PostgreSQL e depois configure o arquivo `.env` na raiz do projeto:

```env
SECRET_KEY=""
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Configurações do banco de dados
DB_NAME=
DB_USER=
DB_PASSWORD=
DB_HOST=
DB_PORT=5432
```

---

### 6. Rodar migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

---

## ▶️ Rodando o projeto

### 🔹 Linux (ou ambientes compatíveis)

```bash
python manage.py tailwind dev
```

---

### 🔹 Windows / caso o comando acima não funcione

Execute em **dois terminais separados**:

#### Terminal 1
```bash
python manage.py tailwind start
```

#### Terminal 2
```bash
python manage.py runserver
```

---

