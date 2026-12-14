# Vitrine

Um site privado, no seu computador, pra ver e validar carrosséis, vídeos, estilos e referências. Fundo escuro, fileiras, card com capa. O clique abre a peça.

O que está em `conteudo/` é **exemplo**. Não é de uma pessoa real. Troque pelos seus arquivos.

- **Passo a passo**, da instalação até o que cada parte da tela faz: [docs/PASSO-A-PASSO.md](docs/PASSO-A-PASSO.md)
- **Vídeo**, com voz, legenda e as telas do exemplo: [docs/como-funciona.mp4](docs/como-funciona.mp4). O texto pra IA que aparece nele é uma versão antiga e mais curta: copie o [desta página](#pedir-pra-uma-ia-fazer).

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

Não precisa arrumar nada antes: a IA separa as peças, mostra o plano e só monta depois do seu ok. Escolha o caminho e copie o texto.

| Onde você usa a IA | Serve pra | Texto |
|---|---|---|
| Programa que abre uma pasta do computador (Claude Code, Codex, Cursor, OpenBot) | Tudo, com vídeo grande | 1 |
| Conversa no navegador ou no celular (ChatGPT, Claude) | Carrosséis e arquivos leves | 2 |

Se der, use o primeiro: não precisa anexar nada.

### Texto 1: a IA abre a pasta

Baixe e extraia o kit, abra a pasta dele no programa, troque as duas linhas e cole:

```text
Monte a minha vitrine com o kit desta pasta. Leia o AGENTS.md do kit e siga ele.

MEUS DADOS
- Meu nome na tela: COLE AQUI
- Pasta dos meus arquivos: COLE AQUI

PRIMEIRO, SÓ OLHE
1. Veja todos os meus arquivos e me mostre uma tabela: cada peça, quais arquivos entram nela, em que ordem, e o status.
2. Diga o que fica de fora e por quê. Arquivo pessoal (senha, documento, boleto) fica sempre de fora, e você não abre.
3. Pergunte numa lista só o que você não conseguiu descobrir, e diga o que faz se eu não responder. Espere o meu ok.

DEPOIS DO MEU OK
4. Copie pra dentro de conteudo/, uma pasta por peça, com os nomes que o kit pede. Não mova, não renomeie e não apague os meus originais.
5. Tire as peças de exemplo do kit.
6. Rode gerar.py e conferir.py. Resolva o que aparecer em "faltando" ou me conte.

REGRAS
- Não invente status, motivo, legenda, link nem ordem. Se eu não disse, deixe sem.
- Não dê nota nas minhas peças e não mude os meus textos.
- Não publique nada na internet.

NO FIM, ME DIGA
O caminho do site/index.html, quantas peças entraram, o que ficou de fora e o que ainda falta de mim.
```

### Texto 2: a conversa no navegador

Ali a IA não vê o seu computador. Anexe dois arquivos ZIP: o do kit e um com as suas peças. Antes, tire senha, documento e o que for pessoal: o anexo vai pra empresa da IA. Depois troque o nome e cole:

```text
Monte a minha vitrine com o kit que anexei. Leia o AGENTS.md do kit e siga ele.

MEUS DADOS
- Meu nome na tela: COLE AQUI
- Anexei dois ZIP: o kit e os meus arquivos. Extraia os dois e trabalhe nas cópias.
- Se você não consegue extrair ZIP e rodar Python aqui, pare e me avise. Não finja que rodou.

PRIMEIRO, SÓ OLHE
1. Veja todos os meus arquivos e me mostre uma tabela: cada peça, quais arquivos entram nela, em que ordem, e o status.
2. Diga o que fica de fora e por quê. Arquivo pessoal (senha, documento, boleto) fica sempre de fora, e você não abre.
3. Pergunte numa lista só o que você não conseguiu descobrir, e diga o que faz se eu não responder. Espere o meu ok.

DEPOIS DO MEU OK
4. Copie pra dentro de conteudo/, uma pasta por peça, com os nomes que o kit pede. Não mova, não renomeie e não apague os meus originais.
5. Tire as peças de exemplo do kit.
6. Rode gerar.py e conferir.py. Resolva o que aparecer em "faltando" ou me conte.

REGRAS
- Não invente status, motivo, legenda, link nem ordem. Se eu não disse, deixe sem.
- Não dê nota nas minhas peças e não mude os meus textos.
- Não publique nada na internet.

NO FIM
Me devolva um ZIP da vitrine pronta pra eu baixar, sem o arquivo docs/como-funciona.mp4, pra ficar leve. Diga quantas peças entraram, o que ficou de fora e o que ainda falta de mim.
```

Baixe o ZIP que ela devolver, extraia e abra `site/index.html`.

### Depois, no dia a dia

```text
Aprovei: NOME DA PEÇA. Reprovei: NOME DA PEÇA, porque MOTIVO.
Escreva isso na linha Status de cada uma, rode gerar.py e conferir.py e me diga o que mudou.
```

O manual que a IA segue é o [AGENTS.md](AGENTS.md).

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
