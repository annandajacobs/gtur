# GTur Backend — Django

## Instalação

```bash
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
```

## Configuração

Copie o `.env.example` para `.env` e preencha com seus dados:

```bash
copy .env.example .env
```

## Banco de dados

```bash
python manage.py migrate
python manage.py seed
```

## Rodar o servidor

```bash
python manage.py runserver
```

---

## Endpoints

### Auth
| Método | Rota | Descrição |
|--------|------|-----------|
| POST | /api/auth/login/ | Login (retorna JWT) |
| POST | /api/auth/refresh/ | Refresh do token |

### Usuários
| Método | Rota | Auth |
|--------|------|------|
| POST | /api/usuarios/ | Criar conta |
| GET | /api/usuarios/listar/ | ✓ |
| GET | /api/usuarios/{id}/ | ✓ |
| PATCH | /api/usuarios/{id}/atualizar/ | ✓ |
| DELETE | /api/usuarios/{id}/deletar/ | ✓ |

### Categorias
| Método | Rota |
|--------|------|
| GET | /api/categorias/ |

### Lugares
| Método | Rota |
|--------|------|
| GET | /api/lugares/ |
| GET | /api/lugares/{id}/ |
| GET | /api/lugares/categoria/{id}/ |

### Passeios
| Método | Rota | Auth |
|--------|------|------|
| GET | /api/passeios/ | |
| GET | /api/passeios/{id}/ | |
| GET | /api/passeios/categoria/{id}/ | |
| POST | /api/passeios/criar/ | ✓ |
| PATCH | /api/passeios/{id}/atualizar/ | ✓ |
| DELETE | /api/passeios/{id}/deletar/ | ✓ |

### Favoritos
| Método | Rota | Auth |
|--------|------|------|
| GET | /api/favoritos/ | ✓ |
| POST | /api/favoritos/add/ | ✓ |
| DELETE | /api/favoritos/remove/ | ✓ |

### Tábua de Maré
| Método | Rota | Params |
|--------|------|--------|
| GET | /api/mare/ | lat, lon, estado |
