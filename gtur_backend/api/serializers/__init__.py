from .categoria import CategoriaSerializer
from .usuario import UsuarioSerializer, UsuarioCriarSerializer, LoginSerializer
from .lugar import LugarSerializer, LugarSimplificadoSerializer, FotoSerializer
from .passeio import PasseioSerializer
from .avaliacao_passeio import AvaliacaoPasseioSerializer

__all__ = [
    'CategoriaSerializer',
    'UsuarioSerializer',
    'UsuarioCriarSerializer',
    'LoginSerializer',
    'LugarSerializer',
    'LugarSimplificadoSerializer',
    'FotoSerializer',
    'PasseioSerializer',
    'AvaliacaoPasseioSerializer'
]
