"""Aplica o projeto_corrigido.zip por cima do projeto. NÃO mexe no seu banco (.db).

Como usar: coloque este arquivo e o projeto_corrigido.zip na pasta do projeto
(a mesma onde está o run.py) e rode:  python aplicar_correcao.py
"""
import re
import sys
import zipfile
from pathlib import Path

raiz = Path(__file__).resolve().parent
zip_path = raiz / "projeto_corrigido.zip"

if not (raiz / "run.py").exists():
    sys.exit("ERRO: coloque este arquivo na pasta do projeto (onde está o run.py).")
if not zip_path.exists():
    sys.exit("ERRO: coloque o projeto_corrigido.zip na mesma pasta deste arquivo.")

n = 0
with zipfile.ZipFile(zip_path) as z:
    for nome in z.namelist():
        if nome.endswith("/") or nome.endswith(".db"):
            continue
        destino = raiz / nome
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_bytes(z.read(nome))
        n += 1
print(f"{n} arquivos copiados.")

# Segurança: templates que ainda usam o base antigo ou nomes de bloco antigos
corrigidos = 0
for f in (raiz / "app" / "front_end").rglob("*.html"):
    t = f.read_text(encoding="utf-8")
    novo = t.replace('{% extends "base.html" %}', '{% extends "base2.html" %}')
    if 'extends "base2.html"' in novo:
        novo = novo.replace("{% block title %}", "{% block titulo %}")
        novo = novo.replace("{% block content %}", "{% block conteudo %}")
    if novo != t:
        f.write_text(novo, encoding="utf-8")
        corrigidos += 1
        print("ajustado:", f.relative_to(raiz))

# Confere se os arquivos principais existem
obrigatorios = [
    "app/front_end/explorar/cardapio.html",
    "app/front_end/explorar/favoritos.html",
    "app/front_end/explorar/_restaurante_card.html",
    "app/front_end/gestao/index.html",
    "app/front_end/restaurantes/list.html",
    "app/front_end/restaurantes/form.html",
    "app/front_end/produtos/list.html",
    "app/front_end/produtos/form.html",
]
faltando = [p for p in obrigatorios if not (raiz / p).exists()]
print("OK! Tudo no lugar." if not faltando else f"FALTANDO: {faltando}")
print("Agora pare o servidor e rode: python run.py  (abra http://localhost:5000)")
