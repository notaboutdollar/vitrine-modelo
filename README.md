# Vitrine

Um site privado, no seu computador, pra ver e validar carrosséis, vídeos, estilos e referências. Fundo escuro, fileiras, card com capa. O clique abre a peça.

O que está em `conteudo/` é **exemplo**. Não é de uma pessoa real. Troque pelos seus arquivos.

O caminho completo, da instalação até o que cada parte da tela faz, está no [passo a passo](PASSO-A-PASSO.md). O vídeo, com voz, legenda e as telas do exemplo: [como funciona](como-funciona.mp4).

## Abrir o exemplo

Abra [site/index.html](site/index.html) no navegador. Não precisa de conta nem de internet.

## Montar o seu

1. Em `casa.json`, troque `Seu nome` pelo seu nome e, se quiser, a cor.
2. Apague as pastas de exemplo e coloque as suas, no mesmo formato. O mapa está no [AGENTS.md](AGENTS.md).
3. No terminal, dentro desta pasta:

```bash
python gerar.py
python conferir.py
```

4. Abra de novo o `site/index.html`.

A linha `Status:` do arquivo decide a pasta: rascunho fica em "Falta o seu ok", e aprovado, reprovado e postado vão cada um pra sua pasta. Sem essa linha, o card mostra "sem status".

## Pedir pra uma IA fazer

Clone este repositório e cole isto pra IA:

```text
Monta a minha vitrine com este kit. Leia o AGENTS.md e siga ele.
Meus arquivos estão em: COLE AQUI A PASTA.
Meu nome na tela: COLE AQUI.
Não publique na internet. No fim, me dê o caminho do site/index.html.
```

Serve pra qualquer IA que leia o repositório (Claude, Codex, Cursor, OpenBot ou outra). Ela não precisa conhecer quem fez este kit.

## O que este kit não faz

- Não posta nas redes.
- Não guarda senha.
- Não leva o conteúdo de outra pessoa.
- Não sobe sozinho pra internet. Rascunho e vídeo de terceiros ficam no seu computador, a menos que você peça pra publicar.
