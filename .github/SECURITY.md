# Segurança

## O que o kit faz e o que não faz

- Roda só no seu computador. O site abre direto do arquivo, sem servidor, sem conta e sem senha.
- Não usa internet. As páginas não carregam nada de fora: fonte, estilo e código vêm da pasta `motor/`.
- Não grava nada sozinho. Não usa cookie. O navegador só lembra se o menu está aberto ou fechado.
- `gerar.py` só lê as suas pastas. Ele escreve em um lugar só: `site/`.
- Texto dos seus arquivos aparece como texto. Código colado num roteiro ou numa legenda não roda na página.
- O `Link:` de uma referência só vira botão se começar com `http://` ou `https://`.
- Só Python, sem biblioteca de fora. Não tem o que instalar nem atualizar além do próprio Python.

Os testes em `testes/testar.py` conferem cada item desta lista a cada mudança.

## Antes de subir a sua cópia pra internet

O exemplo é fictício. As suas peças não são. Se você puser os seus arquivos em `conteudo/` e mandar a pasta pro GitHub, eles ficam onde o repositório estiver.

- Vai guardar a sua cópia no GitHub? Crie o repositório como **privado**.
- Vai publicar o site? Rascunho e vídeo de outra pessoa vão junto. Publique só atrás de senha, e só se você decidiu isso.
- O site já pede aos buscadores pra não aparecer na busca (`noindex`). Isso não é tranca: quem tiver o endereço abre.
- Não ponha senha, chave nem token em `casa.json` ou nos arquivos de conteúdo.

## Achou um problema de segurança?

Abra um aviso privado em **Security → Report a vulnerability**, nesta página do GitHub. Sem essa opção, abra uma issue sem os detalhes e peça um contato.
