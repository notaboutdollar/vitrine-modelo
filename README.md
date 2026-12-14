# Vitrine

Um site privado, no seu computador, pra ver e validar carrosséis, vídeos, estilos e referências. Fundo escuro, fileiras, card com capa. O clique abre a peça.

O que está em `conteudo/` é **exemplo**. Não é de uma pessoa real. Troque pelos seus arquivos.

- **Passo a passo**, da instalação até o que cada parte da tela faz: [docs/PASSO-A-PASSO.md](docs/PASSO-A-PASSO.md)
- **Vídeo**, com voz, legenda e as telas do exemplo: [docs/como-funciona.mp4](docs/como-funciona.mp4)

## Abrir o exemplo

Baixe o kit (**Code**, depois **Download ZIP**), extraia e abra `site/index.html` no navegador. Não precisa de conta, de internet nem instalar nada.

## Montar o seu

1. Em `casa.json`, troque `Seu nome` pelo seu nome e, se quiser, a cor.
2. Apague as pastas de exemplo e coloque as suas, no mesmo formato. O mapa está no [passo a passo](docs/PASSO-A-PASSO.md).
3. No terminal, dentro desta pasta, com o Python 3.11 ou mais novo:

```bash
python gerar.py
python conferir.py
```

4. Abra de novo o `site/index.html`.

A linha `Status:` do arquivo decide a pasta: rascunho fica em "Falta o seu ok", e aprovado, reprovado e postado vão cada um pra sua pasta. Sem essa linha, o card mostra "sem status".

## Pedir pra uma IA fazer

Baixe ou clone este repositório e cole isto pra IA:

```text
Monta a minha vitrine com este kit. Leia o AGENTS.md e siga ele.
Meus arquivos estão em: COLE AQUI A PASTA.
Meu nome na tela: COLE AQUI.
Não publique na internet. No fim, me dê o caminho do site/index.html.
```

Serve pra qualquer IA que leia a pasta (Claude, ChatGPT, Codex, Cursor, OpenBot ou outra). O manual dela é o [AGENTS.md](AGENTS.md).

## O que tem na pasta

| Onde | O que é | Você mexe? |
|---|---|---|
| `casa.json` | Seu nome, a cor e onde estão as peças | Sim |
| `conteudo/` | As peças. Vem com o exemplo | Sim, troque pelas suas |
| `gerar.py` | Refaz o site lendo as pastas | Só roda |
| `conferir.py` | Avisa se alguma página aponta pra arquivo que não existe | Só roda |
| `site/` | O site pronto. É apagado e refeito a cada `gerar.py` | Não |
| `motor/` | O visual e o comportamento do site, com as fontes | Não |
| `testes/` | Testes do kit e o tirador de prints | Não |
| `docs/` | Passo a passo e vídeo | Não |
| `AGENTS.md` | O manual que a IA lê | Não |

## Segurança

- Roda só no seu computador: sem servidor, sem conta, sem senha, sem internet.
- `gerar.py` só lê as suas pastas e só escreve em `site/`.
- Texto dos seus arquivos aparece como texto: código colado num roteiro não roda na página.
- Não posta nas redes e não sobe nada sozinho.
- Vai guardar a sua cópia no GitHub? Crie o repositório como **privado**: as suas peças vão junto.

Os detalhes e como avisar de um problema estão em [.github/SECURITY.md](.github/SECURITY.md).

## Licença

O código é MIT ([LICENSE](LICENSE)). As fontes são de outras pessoas, na licença OFL: veja [motor/marca/LICENCAS.md](motor/marca/LICENCAS.md).
