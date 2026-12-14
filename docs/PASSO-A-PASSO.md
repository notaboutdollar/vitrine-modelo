# Passo a passo

Um site no seu computador, com as capas em fileiras e um menu do lado, pra ver carrosséis, vídeos, estilos e referências e marcar o que você aprovou. O exemplo que vem junto é fictício. Troque pelos seus arquivos.

O vídeo deste caminho, com voz e legenda, do GitHub até o aprovado e o reprovado: [como funciona](como-funciona.mp4). Ele mostra o visual antigo: os passos são os mesmos, só a tela mudou.

```mermaid
flowchart LR
  pastas[Pastas com as peças] --> gerar[python gerar.py]
  gerar --> site[site/index.html]
  site --> olho[Você olha e decide]
  olho --> status[Escreve Status no arquivo]
  status --> gerar
```

A tela não grava sozinha. A decisão fica numa linha do arquivo. O comando `python gerar.py` refaz o site a partir dessas pastas.

## 1. Abrir o exemplo, sem instalar nada

1. Abra [o repositório](https://github.com/notaboutdollar/vitrine-modelo).
2. Aperte **Code** e depois **Download ZIP**.
3. Extraia o ZIP.
4. Dentro da pasta extraída, abra o arquivo `site/index.html` no navegador.

Não precisa de conta, senha nem internet. O nome no topo é "Seu nome" de propósito.

Quem usa Git pode, no lugar do ZIP:

```bash
git clone https://github.com/notaboutdollar/vitrine-modelo.git
```

## 2. Instalar o Python, só quando for pôr os seus arquivos

O exemplo já abre. O Python só entra na hora de trocar o conteúdo e gerar de novo.

1. No Windows, abra [python.org/downloads](https://www.python.org/downloads/) e baixe o Python 3.11 ou mais novo.
2. No instalador, marque **Add python.exe to PATH**. Sem isso, o comando não é achado.
3. Feche e abra de novo o terminal. Confira:

```bash
python --version
```

Tem que aparecer `Python 3.11` ou um número maior. No Mac, o comando costuma ser `python3`.

## 3. Pôr o seu nome

Abra `casa.json`, na pasta do kit, num editor de texto.

| Campo | O que muda |
|---|---|
| `nome` | O nome grande no topo |
| `selo` | A palavra pequena ao lado do nome |
| `cor` | A cor dos botões e detalhes, em código, como `#3dd65c`. Se ela for escura demais pra ler, o site clareia só a letra |
| `pastas` | Onde estão as peças. O padrão é a pasta `conteudo/` |

Se as peças já estão em outra pasta do computador, troque o caminho em `pastas`. Pode ser o caminho completo. Não precisa copiar vídeo grande pra dentro do kit.

## 4. Onde cada peça entra

Apague as pastas de exemplo quando for usar as suas. Até lá, deixe: elas mostram o formato.

| Peça | Pasta | Arquivos |
|---|---|---|
| Carrossel | `conteudo/carrosseis/nome-da-peca/` | `roteiro.md`, imagens em `instagram/` e `tiktok/` |
| Legendas | na mesma pasta | `legenda-instagram.md`, `legenda-tiktok.md` |
| Vídeo | `conteudo/videos/nome-da-peca/` | `ficha.md`, `capa.jpg`, `v1.mp4` até `v4.mp4` |
| Legenda falada e texto do post | na mesma pasta | `v1.srt`, `v1-copy.md` |
| Estilo | `conteudo/estilos/` | um arquivo `.md` por nome |
| Referência | `conteudo/referencias/nome/` | `ficha.md` com a linha `Link:` |

Imagem: png, jpg, jpeg, webp, gif, svg. Vídeo: mp4, mov, webm, m4v. A ordem dos slides é a do número no nome: `01`, `02`, `03`.

No começo do `roteiro.md`, da `ficha.md` ou do estilo:

```markdown
# Título que aparece no card
Status: rascunho
Formato: Photo dump
Estilo: Photo dump
Motivo: só se o status for reprovado
```

No estilo, acrescente `Tipo: video`, `Tipo: carrossel` ou `Tipo: imagem`. A linha `Exemplo: nome-da-pasta` liga o estilo a uma peça que já existe.

Na referência:

```markdown
# Nome da referência
Link: https://endereco-do-post
Tipo: carrossel
```

Essas linhas ficam no começo do arquivo, logo abaixo do título e antes do texto. Linha `Status:` no meio do texto não é lida, e o `gerar.py` avisa.

Palavras de status, e só estas: `rascunho`, `aprovado`, `reprovado`, `postado`. Sem a linha `Status:`, o card mostra **sem status**. O `Link:` precisa começar com `http://` ou `https://`. A data do card é a da última vez que o arquivo foi salvo.

## 5. Gerar de novo

Na pasta do kit, clique na barra de endereço, apague o caminho, escreva `powershell` e aperte Enter. Rode:

```bash
python gerar.py
python conferir.py
```

Abra de novo o `site/index.html`.

`gerar.py` monta o site novo e troca a pasta `site/` por ele, lendo as suas pastas. Ele não mexe nos seus arquivos. Por isso, não guarde nada seu dentro de `site/`. No fim ele diz quantos carrosséis, vídeos, estilos e referências achou. Se algum arquivo que devia existir não está lá, ele lista em **faltando**.

`conferir.py` abre as páginas e testa cada imagem, vídeo e link interno. Se algum não existir, ele para com erro. Se estiver tudo no lugar, a última linha é `ok: todo caminho apontado existe`.

O terceiro comando é opcional. Com o Edge instalado, `python testes/prints.py` salva fotos da tela em `prints/`, no tamanho de computador (1440 px) e de celular (390 px).

## 6. O que a tela faz

| Parte | Função |
|---|---|
| Topo | Nome e busca. A busca olha título e formato, com ou sem acento. |
| Menu do lado | Leva pra cada pasta e mostra quantas peças tem nela. **Fechar menu** deixa só os ícones, e o navegador lembra da sua escolha. No celular ele fica embaixo, e o que não cabe está em **Mais**. |
| Início | A abertura com as suas capas e quantas peças esperam o ok. Embaixo, uma fileira pra cada situação. Referência não entra na abertura. |
| Falta o ok | Rascunho, ou peça sem a linha `Status:`. |
| Aprovados | `Status: aprovado` |
| Reprovados | `Status: reprovado`, com o motivo embaixo do card |
| Postados | `Status: postado` |
| Estilos | Os modelos pelo nome. Aprovado pode ser usado. Reprovado não entra em peça nova. |
| Referências | Posts guardados pra estudar, com o link do original. Não é peça pra aprovar. |
| Tudo | Todas as peças, separadas por formato. |
| Todos, Vídeos, Carrosséis | Dentro de uma pasta de status, mostra só aquele tipo. |
| Card | Capa em pé, status em cima e título embaixo. O clique abre a peça por cima da tela. |
| Carrossel | Slides em sequência. Instagram e TikTok ficam lado a lado, no mesmo número. Embaixo, roteiro e legendas. |
| Vídeo | Versões `v1` a `v4` lado a lado, com a legenda falada e o texto do post. |
| Ver slides / Assistir | Abre em tela cheia. As setas do teclado trocam o slide. Esc fecha. |
| Ícone de pasta | Abre a pasta daqueles arquivos no computador. |

Pra mudar uma decisão, edite a linha `Status:` e rode `python gerar.py` de novo. Não tem botão que grave isso.

## 7. O que isto não faz

- Não posta no Instagram, no TikTok nem em outra rede.
- Não pede senha e não cria conta.
- Não dá nota na peça. Você olha e decide.
- Não publica na internet. Rascunho e vídeo de outra pessoa ficam no seu computador. Publicar só se você pedir, sabendo disso.
- Não usa internet: a tela não carrega nada de fora.

## 8. Cuidado com as suas peças

- Vai guardar a sua cópia no GitHub? Crie o repositório como **privado**. Com as suas peças em `conteudo/`, um repositório público mostra tudo pra qualquer pessoa.
- Não escreva senha nem chave em `casa.json` ou nos arquivos das peças.
- O resto está em [Segurança](../.github/SECURITY.md).

Uma IA que for montar o site pra você lê o [AGENTS.md](../AGENTS.md) e segue estes mesmos passos.
