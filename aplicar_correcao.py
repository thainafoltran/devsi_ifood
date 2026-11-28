"""Aplica as correções por cima do projeto. NÃO mexe no seu banco (.db).

Como usar: deixe este arquivo na pasta do projeto (onde está o run.py), junto com
o projeto_corrigido.zip (ou com a pasta já extraída) e rode:
    python aplicar_correcao.py
"""
import shutil
import sys
import zipfile
from pathlib import Path

raiz = Path(__file__).resolve().parent
MARCA = Path("app/front_end/explorar/cardapio.html")  # arquivo que só existe no pacote novo

if not (raiz / "run.py").exists():
    sys.exit("ERRO: coloque este arquivo na pasta do projeto (onde está o run.py).")

# arquivos a copiar: lista de (nome_relativo, função_que_le_os_bytes)
arquivos = []

zips = list(raiz.rglob("projeto_corrigido.zip"))
pastas = [p for p in raiz.rglob("*") if p.is_dir() and p != raiz and (p / MARCA).exists()]

if pastas:  # pasta já extraída
    origem = sorted(pastas, key=lambda p: len(p.parts))[0]
    print("Usando a pasta extraída:", origem.relative_to(raiz))
    for f in origem.rglob("*"):
        rel = f.relative_to(origem)
        if f.is_file() and f.suffix not in (".db", ".pyc") and "__pycache__" not in rel.parts:
            arquivos.append((rel, f.read_bytes))
elif zips:  # zip
    print("Usando o zip:", zips[0].relative_to(raiz))
    z = zipfile.ZipFile(zips[0])
    for nome in z.namelist():
        if not nome.endswith("/") and not nome.endswith(".db"):
            arquivos.append((Path(nome), lambda n=nome: z.read(n)))
else:
    sys.exit("ERRO: não achei o projeto_corrigido.zip nem a pasta extraída dentro desta pasta.")

for rel, ler in arquivos:
    destino = raiz / rel
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_bytes(ler())
print(f"{len(arquivos)} arquivos copiados.")

# Segurança: templates que ainda usam o base antigo ou nomes de bloco antigos
for f in (raiz / "app" / "front_end").rglob("*.html"):
    t = f.read_text(encoding="utf-8")
    novo = t.replace('{% extends "base.html" %}', '{% extends "base2.html" %}')
    if 'extends "base2.html"' in novo:
        novo = novo.replace("{% block title %}", "{% block titulo %}")
        novo = novo.replace("{% block content %}", "{% block conteudo %}")
    if novo != t:
        f.write_text(novo, encoding="utf-8")
        print("ajustado:", f.relative_to(raiz))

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