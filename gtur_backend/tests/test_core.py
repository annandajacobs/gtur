import pytest
from django.urls import reverse
from faker import Faker

from core.models import Usuario

fake = Faker("pt_BR")


# ─── MODEL ────────────────────────────────────────────────────────────────────

@pytest.mark.django_db
class TestUsuarioModel:
    def test_criar_usuario_com_email(self):
        u = Usuario.objects.create_user(email="user@test.com", password="Senha@1234")
        assert u.email == "user@test.com"
        assert u.username == "user@test.com"

    def test_username_sincronizado_com_email(self):
        u = Usuario.objects.create_user(email="sync@test.com", password="Senha@1234")
        assert u.username == u.email

    def test_criar_superusuario(self):
        u = Usuario.objects.create_superuser(email="admin@test.com", password="Senha@1234")
        assert u.is_staff
        assert u.is_superuser

    def test_create_user_sem_email_levanta_erro(self):
        with pytest.raises(ValueError):
            Usuario.objects.create_user(email="", password="Senha@1234")

    def test_create_superuser_is_staff_false_levanta_erro(self):
        with pytest.raises(ValueError):
            Usuario.objects.create_superuser(
                email="x@test.com", password="Senha@1234", is_staff=False
            )

    def test_create_superuser_is_superuser_false_levanta_erro(self):
        with pytest.raises(ValueError):
            Usuario.objects.create_superuser(
                email="x@test.com", password="Senha@1234", is_superuser=False
            )

    def test_str_retorna_nome_e_email(self):
        u = Usuario.objects.create_user(
            email="str@test.com", password="Senha@1234",
            first_name="João", last_name="Silva"
        )
        assert "str@test.com" in str(u)

    def test_save_sincroniza_username(self):
        u = Usuario.objects.create_user(email="save@test.com", password="Senha@1234")
        u.email = "novo@test.com"
        u.save()
        u.refresh_from_db()
        assert u.username == "novo@test.com"


# ─── CADASTRO ─────────────────────────────────────────────────────────────────

@pytest.mark.django_db
class TestCadastroView:
    url = "/api/auth/cadastrar/"

    def test_cadastro_sucesso(self, api_client, usuario_data):
        res = api_client.post(self.url, usuario_data, format="json")
        assert res.status_code == 201
        assert "usuario" in res.data
        assert "message" in res.data
        assert res.data["usuario"]["email"] == usuario_data["email"].lower()

    def test_cadastro_email_duplicado(self, api_client, usuario, usuario_data):
        usuario_data["email"] = usuario.email
        res = api_client.post(self.url, usuario_data, format="json")
        assert res.status_code == 400

    def test_cadastro_senhas_diferentes(self, api_client, usuario_data):
        usuario_data["confirmar_senha"] = "OutraSenha@999"
        res = api_client.post(self.url, usuario_data, format="json")
        assert res.status_code == 400

    def test_cadastro_senha_curta(self, api_client, usuario_data):
        usuario_data["senha"] = "123"
        usuario_data["confirmar_senha"] = "123"
        res = api_client.post(self.url, usuario_data, format="json")
        assert res.status_code == 400

    def test_cadastro_email_invalido(self, api_client, usuario_data):
        usuario_data["email"] = "naoemail"
        res = api_client.post(self.url, usuario_data, format="json")
        assert res.status_code == 400

    def test_cadastro_normaliza_email(self, api_client, usuario_data):
        usuario_data["email"] = "UPPER@TEST.COM"
        res = api_client.post(self.url, usuario_data, format="json")
        assert res.status_code == 201
        assert Usuario.objects.filter(email="upper@test.com").exists()


# ─── LOGIN ────────────────────────────────────────────────────────────────────

@pytest.mark.django_db
class TestLoginView:
    url = "/api/auth/login/"
    def test_login_sucesso(self, api_client, usuario, usuario_data):
        res = api_client.post(self.url, {
            "email": usuario_data["email"],
            "senha": usuario_data["senha"],
        }, format="json")
        assert res.status_code == 200
        assert "usuario" in res.data
        assert "message" in res.data
        assert res.data["usuario"]["email"] == usuario.email

    def test_login_senha_errada(self, api_client, usuario, usuario_data):
        res = api_client.post(self.url, {
            "email": usuario_data["email"],
            "senha": "SenhaErrada@999",
        }, format="json")
        assert res.status_code == 400

    def test_login_email_inexistente(self, api_client):
        res = api_client.post(self.url, {
            "email": "naoexiste@test.com",
            "senha": "Senha@1234",
        }, format="json")
        assert res.status_code == 400

    def test_login_usuario_inativo(self, api_client, usuario, usuario_data):
        usuario.is_active = False
        usuario.save()
        res = api_client.post(self.url, {
            "email": usuario_data["email"],
            "senha": usuario_data["senha"],
        }, format="json")
        assert res.status_code == 400

    def test_login_retorna_dados_usuario(self, api_client, usuario, usuario_data):
        res = api_client.post(self.url, {
            "email": usuario_data["email"],
            "senha": usuario_data["senha"],
        }, format="json")
        assert res.data["usuario"]["email"] == usuario.email


# ─── LOGOUT ───────────────────────────────────────────────────────────────────

@pytest.mark.django_db
class TestLogoutView:
    url = "/api/auth/logout/"

    def test_logout_sucesso(self, auth_client):
        res = auth_client.post(self.url)
        assert res.status_code == 205

    def test_logout_sem_autenticacao(self, api_client):
        res = api_client.post(self.url)
        assert res.status_code == 401

    def test_logout_token_invalido(self, auth_client):
        # Substitui o cookie por um valor inválido
        auth_client.cookies["refresh_token"] = "tokeninvalido"
        res = auth_client.post(self.url)
        assert res.status_code == 205  # view faz pass no except, sempre retorna 205

    def test_logout_token_ja_usado(self, auth_client):
        auth_client.post(self.url)  # primeiro logout apaga os cookies
        res = auth_client.post(self.url)  # segundo logout sem autenticação
        assert res.status_code == 401


# ─── COOKIE DE REFRESH ────────────────────────────────────────────────────────

@pytest.mark.django_db
class TestCookieRefresh:
    def test_cookie_alcanca_refresh_e_logout(self, auth_client):
        path = auth_client.cookies["refresh_token"]["path"]
        assert "/api/auth/token/refresh/".startswith(path)
        assert "/api/auth/logout/".startswith(path)

    def test_renova_acesso_so_com_o_refresh_token(self, auth_client):
        del auth_client.cookies["access_token"]  # simula o access token expirado
        assert auth_client.get("/api/auth/dados/").status_code == 401

        assert auth_client.post("/api/auth/token/refresh/").status_code == 200
        assert auth_client.get("/api/auth/dados/").status_code == 200

    def test_logout_apaga_cookie_no_mesmo_path(self, auth_client):
        res = auth_client.post("/api/auth/logout/")
        assert res.cookies["refresh_token"]["path"] == "/api/auth/"


# ─── DADOS DO USUÁRIO ─────────────────────────────────────────────────────────

@pytest.mark.django_db
class TestDadosUsuarioView:
    url = "/api/auth/dados/"

    def test_retorna_dados_autenticado(self, auth_client, usuario):
        res = auth_client.get(self.url)
        assert res.status_code == 200
        assert res.data["email"] == usuario.email

    def test_nao_autenticado_retorna_401(self, api_client):
        res = api_client.get(self.url)
        assert res.status_code == 401
