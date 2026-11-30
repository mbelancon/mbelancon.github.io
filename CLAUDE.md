# CLAUDE.md — Site pessoal (mbelancon.github.io)

Regras de trabalho. O estado e a estrutura do site estão no `CONTEXTO.md`: leia antes de começar.

## Regras
- Toda alteração de texto vai nas duas línguas (PT e EN), no `index.html` e nos posts.
- Publicações entram pela lista `PUBS` no fim do `index.html`, nunca direto no HTML.
- Novo post do blog: o Marcos manda o link do vídeo e um parágrafo. Monte o post a partir do
  `_modelo-post.md`, mostre o texto PT/EN para revisão e só publique depois do ok dele.
- Não usar `{{` nem `{%` no `index.html` (ele é copiado como está pelo Jekyll).
- Cores: mudou no `index.html`, mude também em `assets/blog.css`.
- Antes do PR, rodar `jekyll build` e conferir que o `index.html` gerado é idêntico ao original.
- O repositório é público: nada sensível (dados pessoais de alunos, contatos privados, rascunhos, chaves).

## Fluxo
- Branch de trabalho, PR para `main`; o Marcos revisa e faz o merge.
- `CONTEXTO.md` tem cópias iguais na raiz do repositório e na pasta do projeto; ao mudar uma, atualize a outra.
- Ao fim de uma sessão em que algo mudou, proponha as alterações no `CONTEXTO.md` como diff curto.
- Publicação na UTFPR: o site também fica em https://pb.utfpr.edu.br/mbelancon. Depois de um merge em `main`, lembre o Marcos de reenviar
  (artefato `site-utfpr` do workflow + `python scripts/enviar_ftp.py _site`, do PC na rede do campus). Nunca peça nem grave a senha do FTP.
