"""Tira prints do site com o Edge, em 1440 px e em 390 px.

Uso: python testes/prints.py
O Edge não deixa a janela mais estreita que ~500 px. O print de celular
abre a página dentro de um quadro de 390 px.
"""
import html
import os
import shutil
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent.parent
EDGE = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
if not EDGE.exists():
    EDGE = Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe")
TAMANHOS = {"desktop": (1440, 2200), "celular": (390, 2400)}
JANELA_MIN = 520


def paginas(site):
    ids = sorted(p.stem for p in (site / "p").glob("*.html"))
    c = next((i for i in ids if i.startswith("c-")), None)
    v = next((i for i in ids if i.startswith("v-")), None)
    lista = ["index", "index#estilos"]
    if c:
        lista.append(f"p/{c}")
    if v:
        lista.append(f"p/{v}")
    return lista


def moldura(url, w, h, pasta, nome):
    pasta.mkdir(parents=True, exist_ok=True)
    m = pasta / f"moldura-{nome}-{w}x{h}.html"
    m.write_text(
        "<!doctype html><html><head><meta charset='utf-8'><style>"
        ":root{color-scheme:dark}html,body{margin:0;background:#0b0c0a;overflow:hidden}"
        f"iframe{{display:block;border:0;width:{w}px;height:{h}px}}</style></head>"
        f"<body><iframe src=\"{html.escape(url)}\"></iframe></body></html>",
        encoding="utf-8")
    return m.as_uri()


def main():
    if not EDGE.exists():
        print("FALHOU: não achei o Edge neste computador")
        return 1
    site = AQUI / "site"
    saida = AQUI / "prints"
    saida.mkdir(exist_ok=True)
    # Perfil novo a cada rodada: um perfil travado de uma rodada antiga faz o Edge sair sem tirar o print.
    perfil = AQUI / "cache" / f"edge-perfil-{os.getpid()}"
    ok = True
    for pg in paginas(site):
        pg, _, ancora = pg.partition("#")
        arq = site / f"{pg}.html"
        if not arq.exists():
            print(f"FALHOU: não existe {arq}")
            ok = False
            continue
        url = arq.as_uri() + (f"#{ancora}" if ancora else "")
        base = Path(pg).name + (f"-{ancora}" if ancora else "")
        for nome, (w, h) in TAMANHOS.items():
            png = saida / f"{base}-{nome}-{w}.png"
            png.unlink(missing_ok=True)
            alvo = url if w >= JANELA_MIN else moldura(url, w, h, AQUI / "cache" / "molduras", base)
            subprocess.run([
                str(EDGE), "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
                "--allow-file-access-from-files", f"--user-data-dir={perfil}",
                f"--window-size={w},{h}", "--virtual-time-budget=20000", f"--screenshot={png}", alvo,
            ], capture_output=True, timeout=180)
            if png.exists() and png.stat().st_size > 10000:
                print(f"ok: {png.name} ({png.stat().st_size // 1024} KB)")
            else:
                print(f"FALHOU: {png.name}")
                ok = False
    shutil.rmtree(perfil, ignore_errors=True)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
