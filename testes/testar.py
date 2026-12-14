"""Testa o kit de ponta a ponta, numa cópia em pasta temporária. Não mexe no seu conteúdo.

Uso: python testes/testar.py
Cada teste copia o kit, troca o conteúdo, roda o gerar.py e o conferir.py de verdade e olha o resultado.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
SVG = "<svg xmlns='http://www.w3.org/2000/svg' width='10' height='10'><rect width='10' height='10' fill='#333'/></svg>"


def rodar(pasta, script):
    r = subprocess.run([sys.executable, str(pasta / script)], cwd=pasta, capture_output=True, encoding="utf-8", timeout=120)
    return r.returncode, r.stdout + r.stderr


def paginas(pasta):
    return "\n".join(p.read_text(encoding="utf-8") for p in sorted((pasta / "site").rglob("*.html")))


class Kit(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="vitrine-teste-"))
        self.kit = self.tmp / "kit"
        self.kit.mkdir()
        for nome in ("gerar.py", "conferir.py", "casa.json"):
            shutil.copy(KIT / nome, self.kit / nome)
        shutil.copytree(KIT / "motor", self.kit / "motor")
        for nome in ("carrosseis", "videos", "estilos", "referencias"):
            (self.kit / "conteudo" / nome).mkdir(parents=True)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def arquivo(self, caminho, texto):
        p = self.kit / "conteudo" / caminho
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(texto, encoding="utf-8")
        return p

    def carrossel(self, nome, roteiro, slides=2):
        self.arquivo(f"carrosseis/{nome}/roteiro.md", roteiro)
        for n in range(1, slides + 1):
            self.arquivo(f"carrosseis/{nome}/instagram/{n:02d}.svg", SVG)

    def test_exemplo_do_kit_gera_e_confere(self):
        shutil.rmtree(self.kit / "conteudo")
        shutil.copytree(KIT / "conteudo", self.kit / "conteudo")
        codigo, saida = rodar(self.kit, "gerar.py")
        self.assertEqual(codigo, 0, saida)
        self.assertIn("carrosséis: 3 | vídeos: 1 | estilos: 3 | referências: 1", saida)
        codigo, saida = rodar(self.kit, "conferir.py")
        self.assertEqual(codigo, 0, saida)

    def test_conferidor_pega_arquivo_que_sumiu(self):
        self.carrossel("um", "# Um\nStatus: rascunho\n")
        self.assertEqual(rodar(self.kit, "gerar.py")[0], 0)
        self.assertEqual(rodar(self.kit, "conferir.py")[0], 0)
        (self.kit / "conteudo/carrosseis/um/instagram/02.svg").unlink()
        codigo, saida = rodar(self.kit, "conferir.py")
        self.assertEqual(codigo, 1, saida)
        self.assertIn("02.svg", saida)

    def test_texto_com_codigo_aparece_como_texto(self):
        ataque = "<script>alert(1)</script>"
        self.carrossel("a'b c&d", f"# {ataque}\nStatus: rascunho\nFormato: <img src=x onerror=alert(1)>\n\n{ataque} **negrito**\n")
        self.arquivo("carrosseis/a'b c&d/legenda-instagram.md", f"{ataque}\n")
        self.arquivo("videos/v/ficha.md", f"# V\nStatus: reprovado\nMotivo: {ataque}\n")
        self.arquivo("videos/v/v1.srt", f"1\n00:00:00,000 --> 00:00:01,000\n{ataque}\n")
        self.arquivo("estilos/e.md", f"# {ataque}\nTipo: video\n\n{ataque}\n")
        self.arquivo("referencias/r/ficha.md", "# R\nLink: javascript:alert(1)\n")
        self.arquivo("referencias/r2/ficha.md", "# R2\nLink: https://example.com/' onmouseover='alert(1)\n")
        dados = json.loads((self.kit / "casa.json").read_text(encoding="utf-8"))
        dados["nome"], dados["selo"], dados["cor"] = ataque, "<b>x</b>", "red;}</style><script>alert(1)</script>"
        (self.kit / "casa.json").write_text(json.dumps(dados), encoding="utf-8")
        codigo, saida = rodar(self.kit, "gerar.py")
        self.assertEqual(codigo, 0, saida)
        tudo = paginas(self.kit) + (self.kit / "site/ajuste.css").read_text(encoding="utf-8")
        for proibido in ("<script>alert", "<img src=x", "javascript:", "onmouseover='alert", "<b>x</b>", "</style>"):
            self.assertNotIn(proibido, tudo)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", tudo)
        self.assertIn("não começa com http", saida)
        codigo, saida = rodar(self.kit, "conferir.py")   # nome de pasta com aspa, espaço e & continua abrindo
        self.assertEqual(codigo, 0, saida)

    def test_status_so_vale_com_a_palavra_certa_e_no_comeco(self):
        self.carrossel("certo", "# Certo\nStatus: Aprovado\n")
        self.carrossel("errado", "# Errado\nStatus: quase\n")
        self.carrossel("no-meio", "# No meio\n\nUm texto antes.\n\nStatus: aprovado\n")
        self.carrossel("sem", "# Sem\n\nSó texto.\n")
        codigo, saida = rodar(self.kit, "gerar.py")
        self.assertEqual(codigo, 0, saida)
        self.assertIn("aprovados: 1", saida)
        self.assertIn("falta o ok: 3", saida)
        self.assertIn("Status 'quase' não vale", saida)
        self.assertIn("no meio do texto", saida)
        self.assertIn("<span class='chip sem'>sem status</span>", (self.kit / "site/p/c-sem.html").read_text(encoding="utf-8"))

    def test_reprovado_sem_motivo_nao_ganha_motivo(self):
        self.carrossel("r", "# R\nStatus: reprovado\n")
        self.assertEqual(rodar(self.kit, "gerar.py")[0], 0)
        self.assertIn("Sem motivo escrito.", (self.kit / "site/p/c-r.html").read_text(encoding="utf-8"))

    def test_motivo_fica_junto_do_status_e_aparece_uma_vez(self):
        self.carrossel("r", "# R\nStatus: reprovado\nMotivo: letra pequena\n")
        self.arquivo("estilos/e.md", "# E\nTipo: vídeo\nStatus: reprovado\nMotivo: cor errada\n")
        self.assertEqual(rodar(self.kit, "gerar.py")[0], 0)
        for nome, motivo in (("c-r", "letra pequena"), ("e-e", "cor errada")):
            pagina = (self.kit / f"site/p/{nome}.html").read_text(encoding="utf-8")
            aviso = f"<p class='motivo'>{motivo}</p>"
            self.assertEqual(pagina.count(aviso), 1, nome)
            self.assertLess(pagina.index("<div class='p-esq'>"), pagina.index(aviso), nome)

    def test_referencia_nao_vira_destaque_nem_ganha_status(self):
        self.carrossel("minha", "# Minha peça\nStatus: rascunho\n")
        self.arquivo("referencias/alheia/capa.svg", SVG)
        ficha = self.arquivo("referencias/alheia/ficha.md", "# Post alheio\nLink: https://example.com\n")
        depois = ficha.stat().st_mtime + 3600
        os.utime(ficha, (depois, depois))
        codigo, saida = rodar(self.kit, "gerar.py")
        self.assertEqual(codigo, 0, saida)
        home = (self.kit / "site" / "index.html").read_text(encoding="utf-8")
        self.assertIn("<h1>Minha peça</h1>", home)
        self.assertNotIn("<h1>Post alheio</h1>", home)
        self.assertIn("Post alheio", home)
        self.assertNotIn("sem status</span>", paginas(self.kit))

    def test_so_com_referencia_a_home_abre_sem_destaque(self):
        self.arquivo("referencias/alheia/capa.svg", SVG)
        self.arquivo("referencias/alheia/ficha.md", "# Post alheio\nLink: https://example.com\n")
        codigo, saida = rodar(self.kit, "gerar.py")
        self.assertEqual(codigo, 0, saida)
        home = (self.kit / "site" / "index.html").read_text(encoding="utf-8")
        self.assertNotIn("id='inicio'", home)
        codigo, saida = rodar(self.kit, "conferir.py")
        self.assertEqual(codigo, 0, saida)

    def test_pasta_de_conteudo_dentro_do_site_nao_e_apagada(self):
        meu = self.kit / "site" / "meus" / "arquivo.txt"
        meu.parent.mkdir(parents=True)
        meu.write_text("meu", encoding="utf-8")
        dados = json.loads((self.kit / "casa.json").read_text(encoding="utf-8"))
        dados["pastas"]["carrosseis"] = "site/meus"
        (self.kit / "casa.json").write_text(json.dumps(dados), encoding="utf-8")
        codigo, saida = rodar(self.kit, "gerar.py")
        self.assertEqual(codigo, 1, saida)
        self.assertIn("dentro de site/", saida)
        self.assertTrue(meu.exists())

    def test_erro_no_meio_deixa_o_site_antigo_de_pe(self):
        self.carrossel("um", "# Um\nStatus: rascunho\n")
        self.assertEqual(rodar(self.kit, "gerar.py")[0], 0)
        antes = (self.kit / "site/index.html").read_text(encoding="utf-8")
        self.carrossel("Um!", "# Outro com o mesmo endereço\n")   # "um" e "Um!" viram c-um
        codigo, saida = rodar(self.kit, "gerar.py")
        self.assertEqual(codigo, 1, saida)
        self.assertIn("mesmo endereço", saida)
        self.assertEqual(antes, (self.kit / "site/index.html").read_text(encoding="utf-8"))
        self.assertFalse((self.kit / ".site-novo").exists())

    def test_casa_json_quebrado_avisa_sem_despejar_codigo(self):
        (self.kit / "casa.json").write_text("{ nome: sem aspas }", encoding="utf-8")
        codigo, saida = rodar(self.kit, "gerar.py")
        self.assertEqual(codigo, 1, saida)
        self.assertIn("casa.json", saida)
        self.assertNotIn("Traceback", saida)

    def test_o_site_nao_chama_nada_de_fora(self):
        shutil.rmtree(self.kit / "conteudo")
        shutil.copytree(KIT / "conteudo", self.kit / "conteudo")
        self.assertEqual(rodar(self.kit, "gerar.py")[0], 0)
        import re
        de_fora = set(re.findall(r"""(?:src|poster)\s*=\s*["'](https?:[^"']+)""", paginas(self.kit)))
        de_fora |= set(re.findall(r"url\(\s*[\"']?(https?:[^\"')]+)", (self.kit / "site/estilo.css").read_text(encoding="utf-8")))
        js = (self.kit / "site/vitrine.js").read_text(encoding="utf-8")
        self.assertEqual(de_fora, set())
        for chamada in ("fetch(", "XMLHttpRequest", "sendBeacon", "WebSocket", "localStorage", "document.cookie"):
            self.assertNotIn(chamada, js)


if __name__ == "__main__":
    unittest.main(verbosity=2)
