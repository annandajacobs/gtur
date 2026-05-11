# Projeto GTur

Este projeto utiliza:

* Python + Django REST Framework (backend)
* PostgreSQL
* React (frontend web)

---

# ⚠️ IMPORTANTE

O projeto **não usa mais Node.js/Express**.
Agora utilizamos **Django com Django REST Framework**.

---

# Pré-requisitos

Antes de rodar o projeto, você precisa ter instalado:

* Python 3.10+
* pip
* PostgreSQL
* pgAdmin (opcional, mas recomendado)
* Node.js (para o frontend)

---

# Passo 1: Configurar o Banco de Dados

## 1. Criar o banco no PostgreSQL

No pgAdmin ou terminal:

```sql
CREATE DATABASE gtur_db;
```

---

## 2. Configurar o `.env`

Dentro da pasta `gtur_backend`, crie um arquivo `.env` com:

```env
DEBUG=True
SECRET_KEY=sua-chave-secreta-aqui

DB_NAME=nome-do-banco
DB_USER=nome-do-user
DB_PASSWORD=sua-senha
DB_HOST=localhost
DB_PORT=5432
```

Substitua `SUA_SENHA` pela sua senha do PostgreSQL

---

# Passo 2: Instalar dependências

## Backend

```bash
cd gtur_backend
python -m venv venv
source venv/bin/activate # para linux
venv\Scripts\Activate # para windows
pip install -r requirements.txt
```

---

## Frontend

```bash
cd frontend_web/gtur_web
npm install
```

---

# Passo 3: Criar as tabelas (Migrations)

Dentro da pasta `gtur_backend`, rode:

```bash
python manage.py migrate
```

Isso vai:

* Criar as tabelas no banco
* Sincronizar os models do Django

---

## Popular o banco com dados iniciais!!!

```bash
python manage.py seed
```

---

# Passo 4: Rodar o Backend

```bash
cd gtur_backend
python manage.py runserver
```

O backend estará disponível em: `http://localhost:8000`

---

# Passo 5: Rodar o Frontend

```bash
cd frontend_web/gtur_web
npm run dev
```
---
# Passo 6: Rodar os Testes

## Pré-requisito
O PostgreSQL precisa estar rodando com as credenciais configuradas no `.env` antes de rodar os testes do backend.

## Backend
```bash
cd gtur_backend
venv\Scripts\Activate  # Windows
source venv/bin/activate  # Linux/Mac
pytest
```
Os testes cobrem: autenticação (cadastro, login, logout), turismo (categorias, lugares, passeios, combos) e interações (favoritos e avaliações).
Cobertura atual: — 96 testes.

## Frontend
```bash
cd frontend_web/gtur_web
npm test
```
Os testes cobrem: componentes (Header, TourCard) e serviços (authService, destinationService).
Cobertura atual: — 74 testes.
---

# Dependências adicionais do Frontend

Caso necessário:

```bash
npm install tailwindcss@4.1.17
npx tailwindcss init -p
npm install lucide-react
```

---

# ⚠️ Problemas comuns

## Erro de conexão com banco

* Verifique se o PostgreSQL está rodando
* Verifique o `DATABASE_URL` no `.env`

---

## Erro ao rodar migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

---

## Porta já em uso

Troque a porta ao subir o servidor:

```bash
python manage.py runserver 8001
```

---

# Observações

* Não usamos mais Node.js/Express no backend
* O backend agora é em Python com Django REST Framework
* A estrutura do backend está em:

```
gtur_backend/
├── api/
│   ├── models/
│   ├── serializers/
│   ├── views/
│   └── urls.py
├── core/
│   └── settings.py
└── manage.py
```

* As imagens dos lugares e passeios ficam em `gtur_backend/uploads/`
