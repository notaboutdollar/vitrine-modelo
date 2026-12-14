"""Refaz o site a partir das pastas de conteúdo.

Uso: python gerar.py

Lê o casa.json e as pastas que ele aponta (o padrão é conteudo/). Nunca escreve nelas.
Escreve só em site/: monta o site novo numa pasta ao lado e troca no fim, pra um erro
no meio não deixar você sem site. Não usa internet nem nada fora do Python.

O arquivo segue esta ordem: utilidades, leitura das pastas, pedaços de página, páginas, main.
"""
import html
import json
import os
import re
import shutil
import sys
import unicodedata
from datetime import datetime
from pathlib import Path
from urllib.parse import quote

RAIZ = Path(__file__).resolve().parent
SITE = RAIZ / "site"
NOVO = RAIZ / ".site-novo"   # o site é montado aqui e só troca de lugar com site/ quando deu certo
IMG = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg"}
VID = {".mp4", ".mov", ".webm", ".m4v"}
REDES = ("instagram", "tiktok", "slides")
NOME_REDE = {"instagram": "Instagram", "tiktok": "TikTok", "slides": "slides"}
STATUS_OK = {"rascunho", "aprovado", "reprovado", "postado"}
CAMPOS = {"status", "motivo", "formato", "tipo", "link", "exemplo", "estilo"}
FALTANDO = []

PLAY = "<svg viewBox='0 0 24 24' aria-hidden='true'><path d='M6 4l15 8-15 8z' fill='currentColor'/></svg>"
INFO = ("<svg viewBox='0 0 24 24' aria-hidden='true'><circle cx='12' cy='12' r='9.5' fill='none' stroke='currentColor' stroke-width='2'/>"
        "<path d='M12 11v6M12 7.2v.3' stroke='currentColor' stroke-width='2.4' stroke-linecap='round'/></svg>")
BUSCA = ("<svg viewBox='0 0 24 24' aria-hidden='true'><circle cx='10.5' cy='10.5' r='6.5' fill='none' stroke='currentColor' stroke-width='2'/>"
         "<path d='M15.5 15.5L21 21' stroke='currentColor' stroke-width='2' stroke-linecap='round'/></svg>")
XIC = "<svg viewBox='0 0 24 24' aria-hidden='true'><path d='M6 6l12 12M18 6L6 18' stroke='currentColor' stroke-width='2.2' stroke-linecap='round'/></svg>"
ESQ = ("<svg viewBox='0 0 24 24' aria-hidden='true'><path d='M15 4l-8 8 8 8' fill='none' stroke='currentColor' stroke-width='2.4' "
       "stroke-linecap='round' stroke-linejoin='round'/></svg>")
DIR = ("<svg viewBox='0 0 24 24' aria-hidden='true'><path d='M9 4l8 8-8 8' fill='none' stroke='currentColor' stroke-width='2.4' "
       "stroke-linecap='round' stroke-linejoin='round'/></svg>")
PASTA_IC = ("<svg viewBox='0 0 24 24' aria-hidden='true'><path d='M3 6.5A1.5 1.5 0 0 1 4.5 5h4.6l2 2.2h8.4A1.5 1.5 0 0 1 21 8.7v9.8a1.5 1.5 0 0 1-1.5 1.5h-15A1.5 1.5 0 0 1 3 18.5z' "
            "fill='none' stroke='currentColor' stroke-width='1.8' stroke-linejoin='round'/></svg>")


def esc(s):
    return html.escape(str(s), quote=True)


def slug(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-") or "sem-nome"


def ler(p):
    return Path(p).read_text(encoding="utf-8-sig", errors="replace")


def mtime(p):
    return Path(p).stat().st_mtime


def data_br(ts):
    return datetime.fromtimestamp(ts).strftime("%d/%m/%Y")


def plural(n, um, varios):
    return f"{n} {um if n == 1 else varios}"


def dobrar(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s+", " ", s).strip()


def ordem_nome(p):
    m = re.match(r"(\d+)", p.name)
    return (int(m.group(1)) if m else 9999, p.name.lower())


def subpastas(d):
    """Uma pasta por peça. Nome que começa com _ ou ponto fica de fora (rascunho seu, pasta do sistema)."""
    return [p for p in sorted(d.iterdir()) if p.is_dir() and not p.name.startswith(("_", "."))]


def imagens(d):
    if not d or not d.is_dir():
        return []
    return sorted((f for f in d.iterdir() if f.is_file() and f.suffix.lower() in IMG), key=ordem_nome)


def h1(texto):
    for linha in texto.splitlines():
        if linha.startswith("# "):
            return linha[2:].strip()
    return None


def linha_de_campo(linha):
    """("status", "rascunho") se a linha for "Status: rascunho". None se for texto comum."""
    m = re.match(r"(\w+)\s*:\s*(.*)$", linha.strip())
    return (m.group(1).lower(), m.group(2).strip()) if m and m.group(1).lower() in CAMPOS else None


def cabecalho(texto):
    """Os campos do começo do arquivo e a linha de cada um. O começo acaba no primeiro texto comum."""
    campos = {}
    for n, linha in enumerate(texto.splitlines(), 1):
        if not linha.strip() or linha.startswith("# "):
            continue
        par = linha_de_campo(linha)
        if not par:
            break
        campos.setdefault(par[0], (par[1], n))
    return campos


def campo(texto, nome):
    return cabecalho(texto).get(nome.lower(), ("", 0))[0] or None


def status_de(texto, arquivo):
    achado = cabecalho(texto).get("status")
    if not achado:
        if re.search(r"(?im)^\s*status\s*:", texto):
            FALTANDO.append(f"{arquivo}: a linha Status: está no meio do texto e não foi lida. Suba ela pra logo abaixo do título.")
        return None, None
    valor, n = achado[0].lower(), achado[1]
    if valor in STATUS_OK:
        return valor, f"{arquivo.name}, linha {n}"
    FALTANDO.append(f"{arquivo}: Status '{valor}' não vale. Use rascunho, aprovado, reprovado ou postado.")
    return None, None


def link_de(texto, arquivo):
    """O endereço da linha Link:, só se for http ou https. Outro tipo de endereço não vira link."""
    link = campo(texto, "Link") or ""
    if link and not re.match(r"(?i)https?://[^\s<>\"']+$", link):
        FALTANDO.append(f"{arquivo}: o Link '{link[:60]}' não começa com http:// ou https:// e ficou de fora.")
        return ""
    return link


def corpo_md(texto):
    """O texto do arquivo sem o começo (título e campos)."""
    linhas, pulou = [], False
    for linha in texto.splitlines():
        if not pulou:
            if not linha.strip() or linha.startswith("# ") or linha_de_campo(linha):
                continue
            pulou = True
        linhas.append(linha)
    return "\n".join(linhas).strip()


def primeiro_paragrafo(texto):
    bloco = []
    for linha in texto.splitlines():
        if not linha.strip():
            if bloco:
                break
            continue
        if linha.startswith("#"):
            if bloco:
                break
            continue
        bloco.append(linha.strip())
    return re.sub(r"\s+", " ", " ".join(bloco)).strip()


def md_html(texto):
    partes, lista = [], []

    def fechar():
        nonlocal lista
        if lista:
            partes.append("<ul>" + "".join(f"<li>{inline(x)}</li>" for x in lista) + "</ul>")
            lista = []

    for linha in texto.splitlines():
        if re.match(r"^\s*[-*]\s+", linha):
            lista.append(re.sub(r"^\s*[-*]\s+", "", linha))
            continue
        fechar()
        if linha.startswith("### "):
            partes.append(f"<h3>{inline(linha[4:])}</h3>")
        elif linha.startswith("## "):
            partes.append(f"<h2>{inline(linha[3:])}</h2>")
        elif linha.startswith("# "):
            partes.append(f"<h2>{inline(linha[2:])}</h2>")
        elif linha.strip():
            partes.append(f"<p>{inline(linha.strip())}</p>")
    fechar()
    return "\n".join(partes)


def inline(s):
    s = esc(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    return s


def doc(titulo, corpo, aberto=False):
    return (f"<details class='doc'{' open' if aberto else ''}><summary>{esc(titulo)}</summary>"
            f"<div class='md'>{corpo}</div></details>")


def url_de(arquivo, pagina):
    arquivo, pagina = Path(arquivo).resolve(), Path(pagina).resolve()
    try:
        rel = Path(os.path.relpath(arquivo, pagina.parent))
    except ValueError:
        return arquivo.as_uri()
    return "/".join(p if p in (".", "..") else quote(p) for p in rel.parts)


def cor_valida(cor):
    return bool(re.fullmatch(r"#[0-9a-fA-F]{6}", cor or ""))


def casa():
    """Nome, cor e pastas do casa.json. O que vier errado cai no padrão; o que não der pra ler vira erro claro."""
    arq = RAIZ / "casa.json"
    try:
        dados = json.loads(arq.read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        raise SystemExit(f"ERRO: não achei o casa.json em {RAIZ}")
    except ValueError as e:
        raise SystemExit(f"ERRO: o casa.json está com erro de escrita ({e}). Confira aspas e vírgulas.")
    if not isinstance(dados, dict) or not isinstance(dados.get("pastas", {}), dict):
        raise SystemExit("ERRO: o casa.json precisa ser uma lista de campos entre chaves, como no exemplo.")
    pastas = {}
    for chave, padrao in (
        ("carrosseis", "conteudo/carrosseis"),
        ("videos", "conteudo/videos"),
        ("estilos", "conteudo/estilos"),
        ("referencias", "conteudo/referencias"),
    ):
        bruto = str(dados.get("pastas", {}).get(chave, padrao))
        p = Path(bruto)
        pastas[chave] = p if p.is_absolute() else (RAIZ / p).resolve()
    nome = str(dados.get("nome") or "Vitrine").strip()[:40]
    selo = str(dados.get("selo") or "vitrine").strip()[:24]
    cor = dados.get("cor") if cor_valida(dados.get("cor")) else "#3dd65c"
    return {"nome": nome, "selo": selo, "cor": cor, "pastas": pastas}


def chip(p):
    if p["tipo"] == "ref":   # referência não é peça pra aprovar: não tem status
        return ""
    status = p["status"]
    if status in STATUS_OK:
        return f"<span class='chip {status}'>{esc(status)}</span>"
    return "<span class='chip sem'>sem status</span>"


def spans(itens):
    return "".join(f"<span>{esc(x)}</span>" for x in itens if x)


def capa_html(src, forma):
    if src:
        return f"<img loading='lazy' src='{esc(src)}' alt=''>"
    return f"<div class='semcapa'><span>{esc(forma)}</span></div>"


def mais_novo(arquivos, pasta):
    tempos = [mtime(f) for f in arquivos if f and Path(f).exists()]
    return max(tempos) if tempos else mtime(pasta)


# ---------- leitura ----------

def versoes_carrossel(pasta):
    vs = []
    dirs = [pasta] + sorted(p for p in pasta.rglob("*") if p.is_dir())
    for d in dirs:
        subs = {k: imagens(d / k) for k in REDES if (d / k).is_dir() and imagens(d / k)}
        if not subs:
            continue
        vs.append({
            "nome": "peça" if d == pasta else d.relative_to(pasta).as_posix(),
            "dir": d,
            "redes": subs,
            "mtime": mais_novo([f for lst in subs.values() for f in lst], d),
        })
    return vs


def principal_de(vs):
    finais = [v for v in vs if v["nome"].split("/")[-1].lower() == "final"]
    if finais:
        return finais[0]
    return max(vs, key=lambda v: v["mtime"]) if vs else None


def slides_de(versao, rede=None):
    if not versao:
        return []
    if rede:
        return versao["redes"].get(rede, [])
    for k in ("instagram", "slides", "tiktok"):
        if versao["redes"].get(k):
            return versao["redes"][k]
    return []


def carrossel(pasta):
    roteiro = pasta / "roteiro.md"
    texto = ler(roteiro) if roteiro.exists() else ""
    if not roteiro.exists():
        FALTANDO.append(f"{pasta.name}: sem roteiro.md")
    status, fonte = status_de(texto, roteiro) if texto else (None, None)
    vs = versoes_carrossel(pasta)
    principal = principal_de(vs)
    if not principal:
        FALTANDO.append(f"{pasta.name}: sem pasta instagram/, tiktok/ ou slides/")
    capa = slides_de(principal)[:1]
    legendas = sorted(pasta.glob("legenda*.md"))
    corpo = corpo_md(texto)
    sinopse, sinopse_de = "", None
    for f in legendas:
        p = primeiro_paragrafo(corpo_md(ler(f)))
        if p:
            sinopse, sinopse_de = p, f
            break
    if not sinopse and corpo:
        sinopse, sinopse_de = primeiro_paragrafo(corpo), roteiro if roteiro.exists() else None
    arquivos = [f for f in pasta.rglob("*") if f.is_file()]
    return {
        "tipo": "carrossel", "id": "c-" + slug(pasta.name), "pasta": pasta,
        "titulo": h1(texto) or pasta.name, "status": status, "fonte": fonte,
        "motivo": campo(texto, "Motivo") or "", "formato": campo(texto, "Formato") or "sem formato",
        "estilo": campo(texto, "Estilo") or "", "versoes": vs, "principal": principal,
        "capa": capa[0] if capa else None, "legendas": legendas, "roteiro": roteiro if roteiro.exists() else None,
        "corpo": corpo, "sinopse": sinopse, "sinopse_de": sinopse_de,
        "atualizado": mais_novo(arquivos, pasta),
    }


def num_versao(nome):
    m = re.search(r"\bv(\d+)\b", nome, re.I)
    return int(m.group(1)) if m else None


def video(pasta):
    ficha = pasta / "ficha.md"
    texto = ler(ficha) if ficha.exists() else ""
    if not ficha.exists():
        FALTANDO.append(f"{pasta.name}: sem ficha.md")
    status, fonte = status_de(texto, ficha) if texto else (None, None)
    capas = sorted((f for f in pasta.iterdir() if f.is_file() and f.stem.lower() == "capa" and f.suffix.lower() in IMG), key=ordem_nome)
    grupos = {}
    for f in sorted(pasta.iterdir()):
        if not f.is_file() or f.name.lower() == "ficha.md" or f.stem.lower() == "capa":
            continue
        if f.suffix.lower() not in VID | {".srt", ".txt", ".md"}:
            continue
        n = num_versao(f.stem)
        rotulo = f"v{n}" if n else "vídeo"
        g = grupos.setdefault(rotulo, {"rotulo": rotulo, "n": n or 1, "videos": [], "srt": [], "textos": []})
        if f.suffix.lower() in VID:
            g["videos"].append(f)
        elif f.suffix.lower() == ".srt":
            g["srt"].append(f)
        else:
            g["textos"].append(f)
    versoes = sorted(grupos.values(), key=lambda g: (g["n"], g["rotulo"]))
    if not any(v["videos"] for v in versoes):
        FALTANDO.append(f"{pasta.name}: sem arquivo de vídeo (v1.mp4)")
    arquivos = [f for f in pasta.iterdir() if f.is_file()]
    corpo = corpo_md(texto)
    return {
        "tipo": "video", "id": "v-" + slug(pasta.name), "pasta": pasta,
        "titulo": h1(texto) or pasta.name, "status": status, "fonte": fonte,
        "motivo": campo(texto, "Motivo") or "", "estilo": campo(texto, "Estilo") or "",
        "formato": "vídeo", "versoes": versoes, "capa": capas[0] if capas else None,
        "corpo": corpo, "sinopse": primeiro_paragrafo(corpo), "sinopse_de": ficha if ficha.exists() and corpo else None,
        "atualizado": mais_novo(arquivos, pasta), "roteiro": ficha if ficha.exists() else None,
    }


def estilo(arq, pecas):
    texto = ler(arq)
    titulo = h1(texto) or arq.stem
    tipo = (campo(texto, "Tipo") or "video").lower()
    if tipo not in ("video", "carrossel", "imagem"):
        FALTANDO.append(f"{arq.name}: Tipo '{tipo}' não vale. Use video, carrossel ou imagem.")
        tipo = "video"
    status, fonte = status_de(texto, arq)
    exemplo = campo(texto, "Exemplo")
    peca = next((p for p in pecas if exemplo and p["pasta"].name == exemplo), None)
    if exemplo and not peca:
        FALTANDO.append(f"{arq.name}: Exemplo '{exemplo}' não é uma pasta de peça")
    corpo = corpo_md(texto)
    return {
        "tipo": "estilo", "id": "e-" + slug(arq.stem), "pasta": arq.parent, "arquivo": arq,
        "titulo": titulo, "de": tipo, "status": status, "fonte": fonte,
        "motivo": campo(texto, "Motivo") or "", "exemplo": peca, "corpo": corpo,
        "sinopse": primeiro_paragrafo(corpo), "capa": peca["capa"] if peca else None,
        "formato": {"video": "vídeo", "carrossel": "carrossel", "imagem": "imagem"}[tipo],
        "atualizado": mtime(arq),
    }


def referencia(pasta):
    ficha = pasta / "ficha.md"
    texto = ler(ficha) if ficha.exists() else ""
    if not ficha.exists():
        FALTANDO.append(f"{pasta.name}: referência sem ficha.md")
    capas = imagens(pasta)
    videos = sorted(f for f in pasta.iterdir() if f.is_file() and f.suffix.lower() in VID) if pasta.is_dir() else []
    corpo = corpo_md(texto)
    return {
        "tipo": "ref", "id": "r-" + slug(pasta.name), "pasta": pasta,
        "titulo": h1(texto) or pasta.name, "status": None, "fonte": None, "motivo": "",
        "link": link_de(texto, ficha), "formato": (campo(texto, "Tipo") or "referência"),
        "capa": next((f for f in capas if f.stem.lower() == "capa"), None) or (capas[0] if capas else None),
        "video": videos[0] if videos else None, "corpo": corpo, "sinopse": primeiro_paragrafo(corpo),
        "atualizado": mais_novo([f for f in pasta.rglob("*") if f.is_file()], pasta),
    }


def situacao(p):
    return {"aprovado": "aprovados", "reprovado": "reprovados", "postado": "postados"}.get(p["status"], "falta")


# ---------- páginas ----------

def card(p, forma, pagina, busca):
    src = url_de(p["capa"], pagina) if p.get("capa") else ""
    prev = ""
    if p["tipo"] == "carrossel" and p.get("principal"):
        prev = " ".join(url_de(f, pagina) for f in slides_de(p["principal"]))
    attrs = f" data-id='{p['id']}' data-busca='{esc(busca)}'"
    if prev:
        attrs += f" data-prev='{esc(prev)}'"
    elif p["tipo"] == "video":
        arq = next((f for v in p["versoes"] for f in v["videos"]), None)
        if arq:
            attrs += f" data-video='{esc(url_de(arq, pagina))}'"
    elif p["tipo"] == "ref" and p.get("video"):
        attrs += f" data-video='{esc(url_de(p['video'], pagina))}'"
    linha = [data_br(p["atualizado"]), p.get("formato") or ""]
    return (f"<a class='card {forma}' href='p/{p['id']}.html'{attrs}>"
            f"<div class='thumb'>{capa_html(src, p['formato'])}<span class='selo'>{chip(p)}</span>"
            f"<div class='rodape'><div class='t'>{esc(p['titulo'])}</div></div></div>"
            f"<div class='info' hidden><div class='linha'>{chip(p)}{spans(linha)}</div></div></a>")


def fileira(titulo, pecas, forma, pagina, id_=None):
    if not pecas:
        return ""
    idh = f" id='{id_}'" if id_ else ""
    cards = "".join(card(p, forma, pagina, dobrar(" ".join([p["titulo"], p.get("formato") or "", p.get("estilo") or "", p["pasta"].name]))) for p in pecas)
    return (f"<section class='fileira'{idh}><div class='fil-cab'><h2>{esc(titulo)}<span class='conta'>{len(pecas)}</span></h2>"
            f"<div class='paginas' aria-hidden='true'></div></div>"
            f"<div class='fil-corpo'><button class='seta esq' type='button' aria-label='anteriores' hidden>{ESQ}</button>"
            f"<div class='trilho'>{cards}</div>"
            f"<button class='seta dir' type='button' aria-label='próximos'>{DIR}</button></div></section>")


def item_sit(p, pagina):
    forma = "c916" if p["tipo"] == "video" else "c45"
    motivo = f"<p class='motivo'>{esc(p['motivo'] or 'Sem motivo escrito.')}</p>" if p["status"] == "reprovado" else ""
    return f"<div class='item {forma}'>{card(p, forma, pagina, dobrar(p['titulo'] + ' ' + p['pasta'].name))}{motivo}</div>"


def fila_sit(nome, tipo, pecas, pagina):
    forma = "c916" if tipo == "video" else "c45"
    lst = [p for p in pecas if p["tipo"] == tipo]
    corpo = "".join(item_sit(p, pagina) for p in lst)
    return (f"<section class='fileira sub' data-tipo='{tipo}'{' hidden' if not lst else ''}>"
            f"<div class='fil-cab'><h3>{nome}<span class='conta'>{len(lst)}</span></h3><div class='paginas' aria-hidden='true'></div></div>"
            f"<div class='fil-corpo'><button class='seta esq' type='button' aria-label='anteriores' hidden>{ESQ}</button>"
            f"<div class='trilho'>{corpo}</div>"
            f"<button class='seta dir' type='button' aria-label='próximos'>{DIR}</button></div></section>")


def dentro(id_, titulo, sobre, corpo, classe, aberta=False):
    return (f"<section class='dentro {classe}' id='{id_}'{'' if aberta else ' hidden'}>"
            f"<div class='dentro-cab'><h2>{esc(titulo)}</h2><p>{esc(sobre)}</p></div>{corpo}</section>")


def bloco_sit(id_, titulo, sobre, pecas, vazio, pagina, aberta=False):
    filas = fila_sit("Carrosséis", "carrossel", pecas, pagina) + fila_sit("Vídeos", "video", pecas, pagina)
    classe = "sit" if pecas else "sit sem-nada"
    return dentro(id_, titulo, sobre, f"{filas}<p class='fil-vazia'>{esc(vazio)}</p>", classe, aberta)


def grade_estilos(estilos, pagina):
    nomes = (("video", "Vídeo"), ("carrossel", "Carrossel"), ("imagem", "Imagem"))
    html_g = ""
    for tipo, nome in nomes:
        lst = [e for e in estilos if e["de"] == tipo]
        if not lst:
            continue
        itens = []
        for e in lst:
            forma = "c45" if e["de"] == "carrossel" else "c916"
            itens.append(f"<div class='item {forma}'>{card(e, forma, pagina, dobrar(e['titulo'] + ' ' + e['de']))}"
                         f"<div class='est-txt'><b>{esc(e['titulo'])}</b><p>{esc(e['sinopse'] or 'Sem descrição no arquivo.')}</p></div></div>")
        html_g += (f"<section class='fileira sub grade'><div class='fil-cab'><h3>{nome}<span class='conta'>{len(lst)}</span></h3></div>"
                   f"<div class='trilho'>{''.join(itens)}</div></section>")
    return html_g


def billboard(p, pagina):
    capa = url_de(p["capa"], pagina)
    if p["tipo"] == "carrossel":
        slides = slides_de(p["principal"])
        mos = (slides * 12)[:12]
        fundo = "<div class='bb-mosaico' aria-hidden='true'>" + "".join(f"<img src='{esc(url_de(f, pagina))}' alt=''>" for f in mos) + "</div>"
        grupo, acao = slides, "Ver slides"
    else:
        fundo = f"<img class='bb-poster' src='{esc(capa)}' alt=''>"
        grupo = [next((f for v in p["versoes"] for f in v["videos"]), None)] if p["tipo"] == "video" else [p.get("video")]
        grupo = [f for f in grupo if f]
        acao = "Assistir" if grupo else "Ver"
    sin = f"<p class='bb-sinopse'>{esc(p['sinopse'])}</p>" if p.get("sinopse") else ""
    links = "".join(f"<a data-grupo='bb' href='{esc(url_de(f, pagina))}'></a>" for f in grupo)
    botao = f"<button class='btn branco' type='button' data-abre-grupo='bb'>{PLAY}{acao}</button>" if grupo else ""
    return (f"<section class='billboard {p['tipo']}' id='inicio'><img class='bb-borrado' src='{esc(capa)}' alt=''>{fundo}"
            f"<div class='bb-escuro'></div><div class='bb-txt'><div class='bb-capa-cel'><img src='{esc(capa)}' alt=''></div>"
            f"<h1>{esc(p['titulo'])}</h1><div class='linha bb-linha'>{chip(p)}{spans([data_br(p['atualizado']), p.get('formato')])}</div>{sin}"
            f"<div class='botoes'>{botao}<a class='btn cinza' href='p/{p['id']}.html' data-id='{p['id']}'>{INFO}Mais informações</a></div></div>"
            f"<div hidden>{links}</div></section>")


def casca(cfg, titulo, corpo, home, pagina):
    css = "estilo.css" if home else "../estilo.css"
    js = "vitrine.js" if home else "../vitrine.js"
    ajuste = "ajuste.css" if home else "../ajuste.css"
    logo = f"<a class='logo' href='{'index.html' if home else '../index.html'}'>{esc(cfg['nome'])}<span>{esc(cfg['selo'])}</span></a>"
    if home:
        miolo = corpo
    else:
        miolo = (f"<header class='topo solido'>{logo}<a class='voltar' href='../index.html'>← vitrine</a></header>"
                 f"<div class='fora' data-fechar></div><article class='painel'>"
                 f"<a class='fechar' href='../index.html' data-fechar aria-label='fechar'>{XIC}</a>{corpo}</article>")
    extra = "" if home else "<script>if (window.self !== window.top && /[?&]janela\\b/.test(location.search)) document.documentElement.classList.add('embutido');</script>\n"
    return f"""<!doctype html>
<html lang="pt-br"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
{extra}<title>{esc(titulo)}</title>
<link rel="stylesheet" href="{css}"><link rel="stylesheet" href="{ajuste}"></head>
<body class="{'home' if home else 'det'}">
{miolo}
<script src="{js}"></script>
</body></html>"""


def topo_det(p, pagina, fundo, botoes):
    classe = " class='longo'" if len(p["titulo"]) > 60 else ""
    return (f"<div class='p-midia'>{fundo}<div class='p-escuro'></div><div class='p-midia-txt'>"
            f"<h1{classe}>{esc(p['titulo'])}</h1><div class='botoes'>{botoes}</div></div></div>")


def fundo_poster(p, pagina):
    if not p.get("capa"):
        return "<div class='p-grad'></div>"
    c = esc(url_de(p["capa"], pagina))
    return f"<img class='p-borrado' src='{c}' alt=''><img class='p-poster' src='{c}' alt=''>"


def info_det(p, direita):
    linha = [data_br(p["atualizado"]), p.get("formato") or ""]
    sin = f"<p class='sinopse'>{esc(p['sinopse'])}</p>" if p.get("sinopse") else ""
    dirs = "".join(f"<div><span class='rot'>{esc(k)}:</span> {v}</div>" for k, v in direita if v)
    aviso = ""
    if p["status"] == "reprovado":
        aviso = f"<p class='motivo'>{esc(p['motivo'] or 'Sem motivo escrito.')}</p>"
    return (f"{aviso}<div class='p-info'><div class='p-esq'><div class='linha grande'>{chip(p)}{spans(linha)}</div>{sin}</div>"
            f"<div class='p-dir'>{dirs}</div></div>")


def sec(titulo, corpo):
    return f"<section class='p-sec'><h2>{esc(titulo)}</h2>{corpo}</section>"


def sobre(linhas):
    corpo = "".join(f"<div><span class='rot'>{esc(k)}:</span> {v}</div>" for k, v in linhas if v)
    return f"<section class='p-sec sobre'><h2>De onde veio</h2>{corpo}</section>"


def botao_pasta(pasta, pagina):
    return (f"<a class='btn redondo' href='{esc(url_de(pasta, pagina))}' title='abrir a pasta' "
            f"aria-label='abrir a pasta'>{PASTA_IC}</a>")


def grade_slides(versao, pagina, base):
    redes = [k for k in REDES if k in versao["redes"]]
    chaves = {}
    for k in redes:
        for f in versao["redes"][k]:
            m = re.match(r"(\d+)", f.name)
            chaves.setdefault((0, int(m.group(1))) if m else (1, f.name), {})[k] = f
    leg = "lado a lado: " + " · ".join(NOME_REDE[k] for k in redes) if len(redes) > 1 else NOME_REDE[redes[0]]
    h = [f"<p class='slides-leg mut'>{esc(leg)}</p><div class='slides c{len(redes)}'>"]
    for c in sorted(chaves):
        figs = []
        for k in redes:
            f = chaves[c].get(k)
            if f:
                u = esc(url_de(f, pagina))
                figs.append(f"<figure><a href='{u}' data-grupo='{base}-{k}'><img loading='lazy' src='{u}' alt=''></a>"
                            f"<figcaption>{esc(f.name)}</figcaption></figure>")
            else:
                FALTANDO.append(f"{versao['dir']}: slide {c[1]} sem {NOME_REDE[k]}")
                figs.append("<figure class='vazio'><div>faltando</div></figure>")
        h.append(f"<div class='par'>{''.join(figs)}</div>")
    return "".join(h) + "</div>"


def hidden_grupo(nome, arquivos, pagina):
    return "<div hidden>" + "".join(f"<a data-grupo='{nome}' href='{esc(url_de(f, pagina))}'></a>" for f in arquivos) + "</div>"


def pagina_carrossel(p, cfg, todos):
    pagina = SITE / "p" / f"{p['id']}.html"
    principal = p["principal"]
    slides = slides_de(principal)
    if slides:
        fundo = "<div class='p-tira'>" + "".join(f"<img src='{esc(url_de(f, pagina))}' alt=''>" for f in slides[:6]) + "</div>"
        botao = f"<button class='btn branco' type='button' data-abre-grupo='ver'>{PLAY}Ver slides</button>"
    else:
        fundo, botao = fundo_poster(p, pagina), ""
    redes = ", ".join(NOME_REDE[k] for k in principal["redes"]) if principal else "faltando"
    h = [topo_det(p, pagina, fundo, botao + botao_pasta(p["pasta"], pagina)),
         info_det(p, [("Formato", esc(p["formato"])), ("Redes", esc(redes)),
                      ("Estilo", esc(p["estilo"]) if p["estilo"] else None),
                      ("Versões", esc(", ".join(v["nome"] for v in p["versoes"])) if p["versoes"] else "faltando")])]
    if principal:
        h.append(sec("Slides", grade_slides(principal, pagina, "ver")))
    else:
        h.append(sec("Slides", "<div class='vazio'>faltando: nenhuma pasta de slides</div>"))
    if len(p["versoes"]) > 1:
        outras = "".join(f"<h3 class='sub'>{esc(v['nome'])}</h3>" + grade_slides(v, pagina, slug(v["nome"]))
                         for v in p["versoes"] if v is not principal)
        h.append(sec("Outras versões", outras))
    textos = []
    if p["roteiro"]:
        textos.append(doc("roteiro.md", md_html(p["corpo"]) or "<p class='mut'>Sem texto além dos campos.</p>", True))
    for f in p["legendas"]:
        textos.append(doc(f.name, md_html(corpo_md(ler(f))) or "<p class='mut'>Arquivo vazio.</p>"))
    if textos:
        h.append(sec("Roteiro e legendas", "<div class='faq'>" + "".join(textos) + "</div>"))
    outros = [x for x in todos if x is not p]
    if outros:
        h.append(sec("Mais carrosséis", "<div class='minis'>" + "".join(mini(x, pagina) for x in outros) + "</div>"))
    h.append(sobre([
        ("Pasta", f"<code>{esc(p['pasta'].name)}</code>"),
        ("Status", esc(p["fonte"]) if p["fonte"] else "sem a linha Status: no roteiro.md"),
        ("Sinopse", esc(p["sinopse_de"].name) if p.get("sinopse_de") else "nenhuma legenda com texto"),
        ("Última mudança no arquivo", data_br(p["atualizado"])),
    ]))
    h.append(hidden_grupo("ver", slides, pagina))
    return casca(cfg, f"{p['titulo']} · vitrine", "\n".join(h), False, pagina)


def mini(p, pagina):
    src = url_de(p["capa"], pagina) if p.get("capa") else ""
    forma = "c916" if p["tipo"] == "video" else "c45"
    return (f"<a class='mini' href='{p['id']}.html' data-peca='{p['id']}'><div class='thumb {forma}'>{capa_html(src, p['formato'])}</div>"
            f"<div class='mini-txt'><div class='t'>{esc(p['titulo'])}</div>"
            f"<div class='linha'>{chip(p)}{spans([data_br(p['atualizado'])])}</div></div></a>")


def srt_html(texto):
    itens = []
    for bloco in re.split(r"\n\s*\n", texto.strip()):
        linhas = [l.strip() for l in bloco.splitlines() if l.strip() and not l.strip().isdigit() and "-->" not in l]
        if linhas:
            itens.append(" ".join(linhas))
    if not itens:
        return "<p class='mut'>Legenda vazia.</p>"
    return "<ol class='srt'>" + "".join(f"<li>{esc(x)}</li>" for x in itens) + "</ol>"


def coluna_video(v, pagina):
    col = [f"<div class='vcol'><div class='vtit'><b>{esc(v['rotulo'])}</b></div>"]
    if v["videos"]:
        for f in v["videos"]:
            col.append(f"<video class='vert' controls preload='metadata' src='{esc(url_de(f, pagina))}'></video>")
            col.append(f"<div class='ficha-tec'><span class='mut'>{esc(f.name)}</span></div>")
    else:
        col.append("<div class='vazio'>faltando: o arquivo de vídeo</div>")
    docs = []
    for f in v["srt"]:
        docs.append(f"<details class='doc'><summary>legenda .srt</summary>{srt_html(ler(f))}</details>")
    for f in v["textos"]:
        docs.append(doc(f.name, md_html(corpo_md(ler(f))) or "<p class='mut'>Arquivo vazio.</p>"))
    if not v["srt"]:
        col.append("<div class='mut pq'>sem legenda .srt nesta versão</div>")
    if docs:
        col.append("<div class='faq'>" + "".join(docs) + "</div>")
    return "".join(col) + "</div>"


def pagina_video(p, cfg, todos):
    pagina = SITE / "p" / f"{p['id']}.html"
    primeiro = next((f for v in p["versoes"] for f in v["videos"]), None)
    botao = f"<button class='btn branco' type='button' data-abre-grupo='ver'>{PLAY}Assistir</button>" if primeiro else ""
    h = [topo_det(p, pagina, fundo_poster(p, pagina), botao + botao_pasta(p["pasta"], pagina)),
         info_det(p, [("Estilo", esc(p["estilo"]) if p["estilo"] else None),
                      ("Versões", esc(", ".join(v["rotulo"] for v in p["versoes"])) or "faltando"),
                      ("Capa", esc(p["capa"].name) if p.get("capa") else "faltando: capa.jpg")])]
    if p["versoes"]:
        h.append(sec("Versões lado a lado", "<div class='versoes-lado'>" + "".join(coluna_video(v, pagina) for v in p["versoes"]) + "</div>"))
    else:
        h.append(sec("Versões lado a lado", "<div class='vazio'>faltando: nenhum arquivo de versão</div>"))
    if p["corpo"]:
        h.append(sec("Ficha", "<div class='faq'>" + doc("ficha.md", md_html(p["corpo"]), True) + "</div>"))
    outros = [x for x in todos if x is not p]
    if outros:
        h.append(sec("Mais vídeos", "<div class='minis'>" + "".join(mini(x, pagina) for x in outros) + "</div>"))
    h.append(sobre([
        ("Pasta", f"<code>{esc(p['pasta'].name)}</code>"),
        ("Status", esc(p["fonte"]) if p["fonte"] else "sem a linha Status: na ficha.md"),
        ("Última mudança no arquivo", data_br(p["atualizado"])),
    ]))
    if primeiro:
        h.append(hidden_grupo("ver", [primeiro], pagina))
    return casca(cfg, f"{p['titulo']} · vitrine", "\n".join(h), False, pagina)


def pagina_estilo(e, cfg, estilos):
    pagina = SITE / "p" / f"{e['id']}.html"
    fundo = ""
    if e.get("capa"):
        fundo = "<div class='p-tira'>" + f"<img src='{esc(url_de(e['capa'], pagina))}' alt=''>" + "</div>"
    else:
        fundo = fundo_poster(e, pagina)
    exemplo = None
    if e["exemplo"]:
        exemplo = f"<a href='{e['exemplo']['id']}.html' data-peca='{e['exemplo']['id']}'>{esc(e['exemplo']['titulo'])}</a>"
    h = [topo_det(e, pagina, fundo, ""),
         info_det(e, [("Tipo", esc(e["formato"])), ("Exemplo", exemplo),
                      ("Arquivo", f"<code>{esc(e['arquivo'].name)}</code>")])]
    h.append(sec("O que é", f"<div class='md'>{md_html(e['corpo']) or '<p class=mut>Sem descrição no arquivo.</p>'}</div>"))
    if e["status"] == "reprovado":
        h.append(sec("Motivo", f"<p class='motivo'>{esc(e['motivo'] or 'Sem motivo escrito.')}</p>"))
    outros = [x for x in estilos if x is not e]
    if outros:
        h.append(sec("Outros estilos", "<div class='minis'>" + "".join(mini_estilo(x, pagina) for x in outros) + "</div>"))
    h.append(sobre([
        ("Status", esc(e["fonte"]) if e["fonte"] else "sem a linha Status: no arquivo do estilo"),
        ("Nome", "o título do arquivo. Sem título, o site usa o nome do arquivo."),
    ]))
    return casca(cfg, f"{e['titulo']} · vitrine", "\n".join(h), False, pagina)


def mini_estilo(e, pagina):
    src = url_de(e["capa"], pagina) if e.get("capa") else ""
    forma = "c45" if e["de"] == "carrossel" else "c916"
    return (f"<a class='mini' href='{e['id']}.html' data-peca='{e['id']}'><div class='thumb {forma}'>{capa_html(src, e['formato'])}</div>"
            f"<div class='mini-txt'><div class='t'>{esc(e['titulo'])}</div><div class='linha'>{chip(e)}</div></div></a>")


def pagina_ref(r, cfg, refs):
    pagina = SITE / "p" / f"{r['id']}.html"
    botao = f"<a class='btn branco' href='{esc(r['link'])}' target='_blank' rel='noopener noreferrer'>Ver o post original</a>" if r["link"] else ""
    h = [topo_det(r, pagina, fundo_poster(r, pagina), botao + botao_pasta(r["pasta"], pagina)),
         info_det(r, [("Tipo", esc(r["formato"])), ("Post", f"<a href='{esc(r['link'])}' target='_blank' rel='noopener noreferrer'>original</a>" if r["link"] else None)])]
    if r.get("video"):
        h.append(sec("Vídeo", f"<video class='vert' controls preload='metadata' src='{esc(url_de(r['video'], pagina))}'></video>"))
    if r["corpo"]:
        h.append(sec("Ficha", f"<div class='md'>{md_html(r['corpo'])}</div>"))
    outros = [x for x in refs if x is not r]
    if outros:
        h.append(sec("Mais referências", "<div class='minis'>" + "".join(mini(x, pagina) for x in outros) + "</div>"))
    h.append(sobre([
        ("Pasta", f"<code>{esc(r['pasta'].name)}</code>"),
        ("Link", "a linha Link: da ficha" if r["link"] else "sem a linha Link:"),
    ]))
    return casca(cfg, f"{r['titulo']} · vitrine", "\n".join(h), False, pagina)


def resumo(lst, um, varios):
    return plural(len(lst), um, varios) if lst else ""


def home(cfg, carrosseis, videos, estilos, refs):
    pagina = SITE / "index.html"
    pecas = carrosseis + videos
    com_capa = [p for p in pecas if p.get("capa")]   # referência é de outra pessoa: não vai pro destaque
    bb = max(com_capa, key=lambda p: p["atualizado"]) if com_capa else None
    sit = {s: [p for p in pecas if situacao(p) == s] for s in ("falta", "aprovados", "reprovados", "postados")}
    por_formato = {}
    for p in carrosseis:
        por_formato.setdefault(p["formato"], []).append(p)
    tudo = []
    for formato, lst in sorted(por_formato.items(), key=lambda kv: -len(kv[1])):
        tudo.append(fileira(f"Carrossel · {formato}", lst, "c45", pagina))
    tudo.append(fileira("Vídeos", videos, "c916", pagina, "videos"))

    pastas = [
        ("falta", "Falta o seu ok", "Falta o ok", len(sit["falta"]), bloco_sit(
            "falta", "Falta o seu ok", "Ainda sem o seu ok, ou marcado como rascunho no arquivo.", sit["falta"],
            "Nada esperando o seu ok.", pagina, True)),
        ("aprovados", "Aprovados", "Aprovados", len(sit["aprovados"]), bloco_sit(
            "aprovados", "Aprovados", "A linha Status: aprovado está no arquivo.", sit["aprovados"],
            "Nada aprovado ainda.", pagina)),
        ("reprovados", "Reprovados", "Reprovados", len(sit["reprovados"]), bloco_sit(
            "reprovados", "Reprovados", "A linha Status: reprovado está no arquivo, com o motivo ao lado.", sit["reprovados"],
            "Nada reprovado.", pagina)),
        ("postados", "Postados", "Postados", len(sit["postados"]), bloco_sit(
            "postados", "Já postados", "A linha Status: postado está no arquivo.", sit["postados"],
            "Nada marcado como postado.", pagina)),
        ("estilos", "Estilos", "Estilos", len(estilos), dentro(
            "estilos", "Estilos", "O nome sai do título do arquivo. Aprovado, pode usar. Reprovado, não entra em peça nova.",
            grade_estilos(estilos, pagina) or "<p class='fil-vazia'>Nenhum estilo na pasta.</p>", "geral")),
        ("referencias", "Referências", "Referências", len(refs), dentro(
            "referencias", "Referências", "O que foi guardado pra aprender. Não é peça pra aprovar.",
            fileira("Referências", refs, "c45", pagina) or "<p class='fil-vazia'>Nenhuma referência na pasta.</p>", "geral")),
        ("tudo", "Tudo por tipo", "Tudo", len(pecas), dentro(
            "tudo", "Tudo por tipo", "Todas as peças, em qualquer status.", "".join(tudo) or "<p class='fil-vazia'>Nenhuma peça na pasta.</p>", "geral")),
    ]
    corpo = [billboard(bb, pagina) if bb else ""]
    corpo.append(f"<main class='fileiras{'' if bb else ' sem-bb'}'>")
    corpo.append("<div class='pastas'>" + "".join(
        f"<a class='pasta{' aberta' if i == 'falta' else ''}' href='#{i}' data-pasta='{i}'{' aria-current=true' if i == 'falta' else ''}>"
        f"<span class='pasta-n'>{n}</span><b>{esc(curto)}</b></a>"
        for i, _, curto, n, _ in pastas) + "</div>")
    corpo += [c for *_, c in pastas]
    corpo.append("<p class='nada' hidden>Nada encontrado com esse termo.</p></main>")
    corpo.append("<footer class='rodape-site'><p>O status sai da linha Status: do arquivo. Sem essa linha, o card mostra sem status.</p>"
                 f"<p>Gerado em {datetime.now():%d/%m/%Y %H:%M}. Abre no seu computador. Troque o exemplo em conteudo/ pelos seus arquivos.</p></footer>")
    nav = ("<a href='#inicio' data-inicio>Início</a>" if bb else "") + "".join(
        f"<a href='#{i}' data-pasta='{i}'>{curto}</a>" for i, _, curto, *_ in pastas)
    miolo = (f"<header class='topo'><a class='logo' href='index.html'>{esc(cfg['nome'])}<span>{esc(cfg['selo'])}</span></a>"
             f"<nav class='nav'>{nav}</nav><label class='busca'>{BUSCA}<input type='search' placeholder='Buscar' aria-label='Buscar'></label></header>"
             + "\n".join(corpo))
    return casca(cfg, f"vitrine · {cfg['nome']}", miolo, True, pagina)


def escrever(p, texto):
    """p é o endereço final, dentro de site/. O arquivo nasce na pasta do site novo."""
    p = NOVO / p.relative_to(SITE)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(texto, encoding="utf-8", newline="\n")


def main():
    for saida in (sys.stdout, sys.stderr):   # saída lida por outro programa: acento em UTF-8
        if not saida.isatty():
            saida.reconfigure(encoding="utf-8")
    cfg = casa()
    for chave, pasta in cfg["pastas"].items():
        if not pasta.is_dir():
            print(f"ERRO: pasta não encontrada ({chave}): {pasta}")
            return 1
        if pasta in (SITE, NOVO) or SITE in pasta.parents or NOVO in pasta.parents:
            print(f"ERRO: a pasta de {chave} está dentro de site/, que é apagada a cada geração: {pasta}")
            print("Tire os seus arquivos de lá e aponte o casa.json pra outra pasta.")
            return 1
    if NOVO.exists():
        shutil.rmtree(NOVO)
    (NOVO / "p").mkdir(parents=True)

    carrosseis = [carrossel(d) for d in subpastas(cfg["pastas"]["carrosseis"])]
    videos = [video(d) for d in subpastas(cfg["pastas"]["videos"])]
    pecas = carrosseis + videos
    estilos = [estilo(f, pecas) for f in sorted(cfg["pastas"]["estilos"].glob("*.md"))]
    refs = [referencia(d) for d in subpastas(cfg["pastas"]["referencias"])]

    ids = [p["id"] for p in pecas + estilos + refs]
    repetidos = sorted({i for i in ids if ids.count(i) > 1})
    if repetidos:
        print(f"ERRO: duas pastas viram o mesmo endereço ({', '.join(repetidos)}). Mude o nome de uma delas.")
        shutil.rmtree(NOVO)
        return 1

    for p in carrosseis:
        escrever(SITE / "p" / f"{p['id']}.html", pagina_carrossel(p, cfg, carrosseis))
    for p in videos:
        escrever(SITE / "p" / f"{p['id']}.html", pagina_video(p, cfg, videos))
    for e in estilos:
        escrever(SITE / "p" / f"{e['id']}.html", pagina_estilo(e, cfg, estilos))
    for r in refs:
        escrever(SITE / "p" / f"{r['id']}.html", pagina_ref(r, cfg, refs))
    escrever(SITE / "index.html", home(cfg, carrosseis, videos, estilos, refs))
    escrever(SITE / "ajuste.css", f":root {{\n  --verde: {cfg['cor']};\n  --acento: {cfg['cor']};\n}}\n")
    shutil.copyfile(RAIZ / "motor" / "estilo.css", NOVO / "estilo.css")
    shutil.copyfile(RAIZ / "motor" / "vitrine.js", NOVO / "vitrine.js")
    shutil.copytree(RAIZ / "motor" / "marca", NOVO / "marca")
    if SITE.exists():
        shutil.rmtree(SITE)
    NOVO.rename(SITE)

    n_img = sum(1 for p in carrosseis for v in p["versoes"] for lst in v["redes"].values() for _ in lst)
    n_vid = sum(1 for p in videos for v in p["versoes"] for _ in v["videos"]) + sum(1 for r in refs if r.get("video"))
    print(f"site: {SITE / 'index.html'}")
    print(f"carrosséis: {len(carrosseis)} | vídeos: {len(videos)} | estilos: {len(estilos)} | referências: {len(refs)}")
    print(f"imagens: {n_img} | vídeos: {n_vid}")
    for nome, chave in (("falta o ok", "falta"), ("aprovados", "aprovados"), ("reprovados", "reprovados"), ("postados", "postados")):
        lst = [p["titulo"] for p in pecas if situacao(p) == chave]
        print(f"{nome}: {len(lst)}")
    if FALTANDO:
        print(f"faltando ({len(FALTANDO)}):")
        for x in FALTANDO:
            print("  - " + str(x))
    return 0


if __name__ == "__main__":
    sys.exit(main())
