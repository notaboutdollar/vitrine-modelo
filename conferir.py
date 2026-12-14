"""Confere se todo caminho apontado no site existe.

Uso: python conferir.py
Abre cada página de site/ e testa cada imagem, vídeo, link interno e fonte. Só lê.
Sai com código 1 se faltar qualquer arquivo.
"""
import html
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlparse

ATRIB = re.compile(r"""(?:src|href|poster)\s*=\s*(["'])(.*?)\1""", re.I)
DADOS = re.compile(r"""data-([\w-]+)\s*=\s*(["'])(.*?)\2""", re.I)


def caminho_de(url, pagina):
    url = html.unescape(url or "")
    if not url or url.startswith(("http://", "https://", "mailto:", "#", "data:", "javascript:")):
        return None
    if url.startswith("file:"):
        p = unquote(urlparse(url).path)
        if re.match(r"^/[A-Za-z]:", p):
            p = p[1:]
        return Path(p)
    url = unquote(url.split("#")[0].split("?")[0])
    return (pagina.parent / url).resolve()


def alvos(texto, pagina, site):
    for _, url in ATRIB.findall(texto):
        yield caminho_de(url, pagina)
    for nome, _, valor in DADOS.findall(texto):
        valor = html.unescape(valor)
        nome = nome.lower()
        if nome == "id" and pagina.parent == site:
            yield site / "p" / f"{valor}.html"
        elif nome == "peca":
            yield pagina.parent / f"{valor}.html"
        elif nome in ("prev", "video"):
            for parte in valor.split():
                yield caminho_de(parte, pagina)


def main():
    for saida in (sys.stdout, sys.stderr):   # saída lida por outro programa: acento em UTF-8
        if not saida.isatty():
            saida.reconfigure(encoding="utf-8")
    site = (Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "site").resolve()
    paginas = sorted(site.rglob("*.html"))
    if not paginas:
        print(f"FALHOU: nenhuma página em {site}")
        return 1
    vistos, faltam = set(), []
    for pg in paginas:
        texto = pg.read_text(encoding="utf-8")
        for p in alvos(texto, pg, site):
            if p is None or p in vistos:
                continue
            vistos.add(p)
            if not p.exists():
                faltam.append((pg.name, str(p)))
    for css in sorted(site.rglob("*.css")):
        for url in re.findall(r"""url\(\s*["']?([^"')]+)""", css.read_text(encoding="utf-8")):
            p = caminho_de(url, css)
            if p is None or p in vistos:
                continue
            vistos.add(p)
            if not p.exists():
                faltam.append((css.name, str(p)))
    print(f"caminhos conferidos: {len(vistos)}")
    if faltam:
        print(f"FALHOU: {len(faltam)} caminho(s) não existe(m)")
        for pg, p in faltam:
            print(f"  - {pg}: {p}")
        return 1
    print("ok: todo caminho apontado existe")
    return 0


if __name__ == "__main__":
    sys.exit(main())
