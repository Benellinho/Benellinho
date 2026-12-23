# PDFs de certificados

Coloque nesta pasta os PDFs que você decidir publicar. Depois, na raiz do repositório, execute:

```powershell
python scripts/update_readme.py
```

O script lista os PDFs na seção **Certificados** do README principal. Cada item é um link: o GitHub abre o PDF para visualização, mas não mostra páginas PDF embutidas dentro do README.

Antes de adicionar um arquivo, revise nome completo, email, códigos de verificação, QR codes, assinaturas e outros dados pessoais. Tudo o que for enviado para o repositório público poderá ser visto e baixado por qualquer pessoa. Use um nome de arquivo simples, como `instituicao-curso-2027.pdf`.
