# Personalizar os cartões do perfil

Os cartões do README são arquivos SVG locais. Não dependem do GitSkins nem de um plano Pro.

O README também usa `divisor-secao.svg` antes das seções. Isso leva o vermelho da paleta às áreas com texto e tabelas.

O GitHub controla o fundo geral e o estilo padrão de títulos, links e tabelas do README. Ele remove estilos personalizados do conteúdo Markdown, então essa aparência não pode ser aplicada literalmente a cada texto e célula. Os cartões e divisores SVG mantêm as cores escolhidas sem transformar cursos e links em imagens.

## Cores

Edite os valores `stop-color`, `fill` e `stroke` nos arquivos SVG. A paleta atual é inspirada nas cores que você escolheu:

- `#111115`: preto profundo, usado no fundo e nos cartões
- `#B8141A`: vermelho carmesim, usado nos detalhes
- `#6E0A0E`: vermelho escuro, usado nas bordas e sombras
- `#F2F4F7`: branco gelo, usado no texto principal
- `#7D828A`: cinza metálico, usado no texto secundário

## Textos e números

- `areas-de-interesse.svg`: altere os títulos e as descrições das três áreas.
- `painel-perfil.svg`: altere os valores de contribuições e repositórios nos elementos `<text>`.
- `divisor-secao.svg`: altere a faixa decorativa usada entre as seções.
- `cartao-jornada.svg`: o gerador preenche esse cartão com os dados atuais de `data/courses.json` e `data/study-sessions.json` quando você roda `python scripts/update_readme.py`.
- `tabela-jornada.svg`: o gerador redesenha a tabela visual com os cursos, instituições, estados e progresso usando os dados de `data/courses.json`.

Os números de contribuições e repositórios vieram do exemplo enviado em 26/12/2026. São estáticos e não acompanham o GitHub automaticamente; edite-os quando quiser refletir números novos. O cartão e a tabela da jornada são atualizados pelo gerador junto com os dados dos cursos e sessões.

A tabela SVG é a apresentação visual. Os links dos cursos continuam em `data/courses.json`, mas não são clicáveis dentro da imagem.

Os arquivos usam SVG simples. Você pode editar o texto e as cores em qualquer editor de código, salvar e atualizar o README.

## Referências de layout

Usei como referência de organização cartões de resumo com métricas de aprendizagem e barras de progresso. Não reutilizei os arquivos desses projetos; o cartão do perfil tem estrutura e cores próprias.

- [learning-streak-card](https://github.com/Florian-85/learning-streak-card): exemplo de resumo visual de atividade de aprendizagem.
- [Learning Dashboard](https://github.com/Naveendot55/Learning-Dashboard): exemplo de cartões e barras de progresso por curso.
