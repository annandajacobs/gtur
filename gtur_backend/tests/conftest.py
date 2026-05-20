import pytest
from faker import Faker
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from core.models import Usuario
from turismo.models import Categoria, Lugar, Passeio

fake = Faker("pt_BR")


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def usuario_data():
    email = fake.email()
    return {
        "email": email,
        "first_name": fake.first_name(),
        "last_name": fake.last_name(),
        "telefone": fake.phone_number()[:20],
        "senha": "Senha@1234",
        "confirmar_senha": "Senha@1234",
    }


@pytest.fixture
def usuario(db, usuario_data):
    u = Usuario.objects.create_user(
        email=usuario_data["email"],
        password=usuario_data["senha"],
        first_name=usuario_data["first_name"],
        last_name=usuario_data["last_name"],
    )
    return u


@pytest.fixture
def token(usuario):
    refresh = RefreshToken.for_user(usuario)
    return {
        "access": str(refresh.access_token),
        "refresh": str(refresh),
    }


@pytest.fixture
def auth_client(api_client, token):
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {token['access']}")
    return api_client


@pytest.fixture
def categoria(db):
    return Categoria.objects.create(nome=fake.word().capitalize())


@pytest.fixture
def lugar(db, categoria):
    return Lugar.objects.create(
        nome=fake.city(),
        descricao=fake.text(),
        endereco=fake.address(),
        latitude=-9.66,
        longitude=-35.73,
        categoria=categoria,
    )


@pytest.fixture
def passeio(db, lugar, categoria):
    return Passeio.objects.create(
        nome=fake.sentence(nb_words=3),
        descricao=fake.text(),
        preco="150.00",
        ativo=True,
        categoria=categoria,
        lugar=lugar,
    )
