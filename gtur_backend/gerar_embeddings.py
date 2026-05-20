import django
import os
import json
import sys

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
django.setup()

from sentence_transformers import SentenceTransformer
from turismo.models import Passeio

print("Carregando modelo...")
model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')

print("Buscando passeios do banco...")
passeios = Passeio.objects.all()

textos = []
dados = []

for p in passeios:
    texto = f"{p.nome}. {p.descricao}"
    textos.append(texto)
    dados.append({"id": p.id, "nome": p.nome})

print(f"Gerando embeddings para {len(textos)} passeios...")
embeddings = model.encode(textos)

output = []
for i, dado in enumerate(dados):
    output.append({
        "id": dado["id"],
        "nome": dado["nome"],
        "embedding": embeddings[i].tolist()
    })

with open("embeddings.json", "w", encoding="utf-8") as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

print(f"Embeddings.json gerado com {len(output)} passeios")