import pytest
from django.contrib.auth.tokens import default_token_generator
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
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


# ─── LIMITES CONTRA FORÇA BRUTA ───────────────────────────────────────────────

LOGIN = "/api/auth/login/"


def tentar(api_client, email, senha="SenhaErrada@999", **extra):
    return api_client.post(LOGIN, {"email": email, "senha": senha}, format="json", **extra)


@pytest.mark.django_db
class TestLimitesDeLogin:
    @pytest.fixture(autouse=True)
    def limites(self, settings):
        settings.LOGIN_FALHAS_POR_CONTA = 3
        settings.LOGIN_BLOQUEIO_MINUTOS = 15
        settings.LIMITE_LOGIN_POR_IP = "100/min"

    def test_bloqueia_a_conta_depois_das_falhas_mesmo_com_a_senha_certa(self, api_client, usuario, usuario_data):
        for _ in range(3):
            assert tentar(api_client, usuario_data["email"]).status_code == 400
        res = tentar(api_client, usuario_data["email"], usuario_data["senha"])
        assert res.status_code == 429
        assert "15 minutos" in res.data["detail"]

    def test_bloqueio_vale_para_qualquer_ip_e_ignora_maiusculas(self, api_client, usuario, usuario_data):
        for i in range(3):
            tentar(api_client, usuario_data["email"].upper(), REMOTE_ADDR=f"10.0.0.{i}")
        assert tentar(api_client, usuario_data["email"], REMOTE_ADDR="10.0.0.99").status_code == 429

    def test_email_inexistente_tambem_bloqueia(self, api_client):
        # Mesma resposta para e-mail cadastrado ou não: o bloqueio não revela quais existem.
        for _ in range(3):
            tentar(api_client, "naoexiste@test.com")
        assert tentar(api_client, "naoexiste@test.com").status_code == 429

    def test_login_certo_zera_as_falhas(self, api_client, usuario, usuario_data):
        for _ in range(2):
            tentar(api_client, usuario_data["email"])
        assert tentar(api_client, usuario_data["email"], usuario_data["senha"]).status_code == 200
        for _ in range(2):
            tentar(api_client, usuario_data["email"])
        assert tentar(api_client, usuario_data["email"], usuario_data["senha"]).status_code == 200

    def test_bloqueio_de_uma_conta_nao_afeta_outra(self, api_client, usuario, usuario_data):
        for _ in range(3):
            tentar(api_client, "outra@test.com")
        assert tentar(api_client, usuario_data["email"], usuario_data["senha"]).status_code == 200

    def test_bloqueio_acaba_quando_o_tempo_passa(self, api_client, usuario, usuario_data):
        from django.core.cache import cache
        for _ in range(3):
            tentar(api_client, usuario_data["email"])
        cache.clear()  # equivale aos 15 minutos expirando
        assert tentar(api_client, usuario_data["email"], usuario_data["senha"]).status_code == 200

    def test_limite_por_ip(self, api_client, settings):
        settings.LIMITE_LOGIN_POR_IP = "3/min"
        for i in range(3):
            assert tentar(api_client, f"u{i}@test.com").status_code == 400
        res = tentar(api_client, "u9@test.com")
        assert res.status_code == 429
        assert res.data["detail"] == "Muitas tentativas. Tente de novo em 1 minuto."
        assert "Retry-After" in res

    def test_x_forwarded_for_forjado_nao_escapa_do_limite_por_ip(self, api_client, settings):
        settings.LIMITE_LOGIN_POR_IP = "3/min"
        for i in range(3):
            tentar(api_client, f"u{i}@test.com", HTTP_X_FORWARDED_FOR=f"1.2.3.{i}")
        assert tentar(api_client, "u9@test.com", HTTP_X_FORWARDED_FOR="9.9.9.9").status_code == 429

    def test_limite_de_cadastro_por_ip(self, api_client, settings, usuario_data):
        settings.LIMITE_CADASTRO_POR_IP = "1/hour"
        assert api_client.post("/api/auth/cadastrar/", usuario_data, format="json").status_code == 201
        outro = {**usuario_data, "email": "outro@test.com"}
        res = api_client.post("/api/auth/cadastrar/", outro, format="json")
        assert res.status_code == 429
        assert res.data["detail"] == "Muitas tentativas. Tente de novo em 60 minutos."

    def test_limite_de_recuperacao_de_senha_por_ip(self, api_client, settings):
        settings.LIMITE_RECUPERACAO_SENHA_POR_IP = "2/hour"
        for _ in range(2):
            assert api_client.post("/api/auth/password-reset/", {"email": "x@test.com"},
                                   format="json").status_code == 200
        assert api_client.post("/api/auth/password-reset-confirm/abc/def/", {"new_password1": "x"},
                               format="json").status_code == 429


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


# ─── SENHAS ───────────────────────────────────────────────────────────────────

@pytest.mark.django_db
class TestValidacaoDeSenha:
    @pytest.mark.parametrize("senha", ["1", "12345678", "", None, 12345678])
    def test_alterar_senha_rejeita_senha_invalida(self, auth_client, usuario, usuario_data, senha):
        res = auth_client.patch("/api/auth/alterar-senha/", {
            "senha_atual": usuario_data["senha"], "nova_senha": senha,
        }, format="json")
        assert res.status_code == 400
        usuario.refresh_from_db()
        assert usuario.check_password(usuario_data["senha"])

    def test_redefinicao_rejeita_senha_fraca(self, api_client, usuario):
        uid = urlsafe_base64_encode(force_bytes(usuario.pk))
        token = default_token_generator.make_token(usuario)
        res = api_client.post(f"/api/auth/password-reset-confirm/{uid}/{token}/",
                              {"new_password1": "1"}, format="json")
        assert res.status_code == 400

    def test_cadastro_rejeita_senha_comum(self, api_client, usuario_data):
        usuario_data["senha"] = usuario_data["confirmar_senha"] = "12345678"
        res = api_client.post("/api/auth/cadastrar/", usuario_data, format="json")
        assert res.status_code == 400
        assert "senha" in res.data


# ─── LINK DE RECUPERAÇÃO ──────────────────────────────────────────────────────

@pytest.mark.django_db
def test_link_de_recuperacao_usa_frontend_url(api_client, usuario, settings, mailoutbox):
    settings.FRONTEND_URL = "https://gtur.example.com"
    res = api_client.post("/api/auth/password-reset/", {"email": usuario.email}, format="json")
    assert res.status_code == 200
    assert "https://gtur.example.com/api/auth/password-reset-confirm/" in mailoutbox[0].body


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
