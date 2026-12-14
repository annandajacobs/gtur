# Projeto GTur

Este projeto utiliza:

* Python + Django REST Framework (backend)
* PostgreSQL
* React (frontend web)

## Sobre o projeto

O Gtur nasceu da parceria com uma agência de turismo real, com o objetivo de desenvolver uma solução web sob medida para suas necessidades. A proposta foi criar um sistema que fosse além de um simples catálogo de passeios, funcionando também como um guia turístico de Maceió e uma ferramenta de recomendação personalizada para os clientes.

## Funcionalidades
* Catálogo de passeios — listagem completa dos passeios e serviços oferecidos pela agência
* Mapa de pontos turísticos — os principais pontos turísticos de Maceió, com localização e informações
* Recomendação com NLP — o usuário descreve o que procura (ex: "quero um lugar tranquilo para relaxar com a família") e o sistema sugere os passeios da empresa mais adequados ao perfil, usando processamento de linguagem natural
* Favoritos — o usuário pode salvar os passeios e pontos turísticos de seu interesse
* Perfil de usuário
* Contato direto com a agência

## Sumário
* [Pré-requisitos](#pré-requisitos)
* [Passo 1: Configurar o Banco de Dados](#passo-1-configurar-o-banco-de-dados)
  * [1. Criar o banco no PostgreSQL](#1-criar-o-banco-no-postgresql)
  * [2. Configurar o `.env`](#2-configurar-o-env)
* [Passo 2: Instalar dependências](#passo-2-instalar-dependências)
  * [Backend](#backend)
  * [Frontend](#frontend)
* [Passo 3: Criar as tabelas (Migrations)](#passo-3-criar-as-tabelas-migrations)
* [Passo 4: Rodar o Backend](#passo-4-rodar-o-backend)
* [Passo 5: Rodar o Frontend](#passo-5-rodar-o-frontend)
* [Passo 6: Rodar os Testes](#passo-6-rodar-os-testes)
  * [Pré-requisito (Testes)](#pré-requisito-testes)
  * [Testes do Backend](#testes-do-backend)
  * [Testes do Frontend](#testes-do-frontend)
  * [Dependências adicionais do Frontend](#dependências-adicionais-do-frontend)
* [Passo 7: Análise de Segurança](#passo-7-análise-de-segurança)
  * [Pré-requisito (Segurança)](#pré-requisito-segurança)
  * [Verificar configurações de segurança do Django](#verificar-configurações-de-segurança-do-django)
  * [Verificar vulnerabilidades nas dependências](#verificar-vulnerabilidades-nas-dependências)
  * [Verificar patterns inseguros no código](#verificar-patterns-inseguros-no-código)
  * [Verificar vulnerabilidades no frontend](#verificar-vulnerabilidades-no-frontend)
* [Documentação da API](#links-úteis)

---

## Pré-requisitos

Antes de rodar o projeto, você precisa ter instalado:

* Python 3.10+
* pip
* PostgreSQL
* pgAdmin (opcional, mas recomendado)
* Node.js (para o frontend)

---

## Passo 1: Configurar o Banco de Dados

### 1. Criar o banco no PostgreSQL

No pgAdmin ou terminal:

```sql
CREATE DATABASE gtur_db;
```

---

### 2. Configurar o `.env`

Dentro da pasta `gtur_backend`, crie um arquivo `.env` com:

```env
SECRET_KEY=
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
CORS_ALLOWED_ORIGINS=

DB_NAME=
DB_USER=
DB_PASSWORD=
DB_HOST=localhost
DB_PORT=5432

BREVO_API_KEY=
BREVO_SENDER_EMAIL=
BREVO_SENDER_NAME=Gtur
FRONTEND_URL=
```

---

## Passo 2: Instalar dependências

### Backend

```bash
cd gtur_backend
python -m venv venv
source venv/bin/activate # para linux
venv\Scripts\Activate # para windows
pip install -r requirements.txt
```

---

### Frontend

```bash
cd frontend_web/gtur_web
npm install
```

---

## Passo 3: Criar as tabelas (Migrations)

Dentro da pasta `gtur_backend`, rode:

```bash
python manage.py makemigrations core
python manage.py makemigrations turismo
python manage.py makemigrations interacoes
python manage.py migrate
```

Isso vai:

* Criar as tabelas no banco
* Sincronizar os models do Django

### Importar a tábua de marés

```bash
python manage.py importar_mare
```

Baixa a tábua do ano do Porto de Maceió (dados da Marinha, via [tabuamare.api.br](https://tabuamare.api.br)) para o banco. A API só publica o ano corrente: rode de novo no início de cada ano. Se algum mês falhar, o próprio comando mostra como repetir só ele.


---

## Passo 4: Rodar o Backend

```bash
cd gtur_backend
python manage.py runserver
```

O backend estará disponível em: `http://localhost:8000`

---

## Passo 5: Rodar o Frontend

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

### Dependências adicionais do Frontend

Caso necessário:

```bash
npm install tailwindcss@4.1.17
npx tailwindcss init -p
npm install lucide-react
```

# Passo 7: Análise de Segurança

## Pré-requisito
Instalar as ferramentas de análise:
```bash
cd gtur_backend
venv\Scripts\Activate  # Windows
source venv/bin/activate  # Linux/Mac
pip install bandit safety
```

## Verificar configurações de segurança do Django
```bash
cd gtur_backend
python manage.py check --deploy
```
Aponta configurações inseguras para produção: `DEBUG=True`, `SECRET_KEY` fraca, cookies sem `Secure`, etc. arnings são esperados em ambiente local.

## Verificar vulnerabilidades nas dependências
```bash
cd gtur_backend
safety scan
```
Cruza as dependências instaladas com o banco de CVEs públicos e reporta vulnerabilidades conhecidas.

## Verificar patterns inseguros no código
```bash
cd gtur_backend
bandit -r . -x ./venv,./tests
```
Varre o código Python em busca de patterns inseguros: `csrf_exempt`, senhas hardcoded, uso de `eval`, `subprocess`, `use_https=False`, etc.

## Verificar vulnerabilidades nas dependências do frontend
```bash
cd frontend_web/gtur_web
npm audit
```
Cruza as dependências do `node_modules` com o banco de vulnerabilidades do npm.

---

## Links úteis:

### Documentação da API
http://localhost:8000/api/docs/

### Painel de Admin
http://127.0.0.1:8000/painel-administrativo/

