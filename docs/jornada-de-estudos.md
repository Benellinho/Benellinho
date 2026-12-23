# Manter a jornada de aprendizado

Esta é a primeira jornada de estudos organizada do perfil. O período planejado é de dezembro de 2026 a fevereiro de 2027 (12/2026–02/2027). As datas individuais dos cursos continuam sem preenchimento até que o estudo de cada curso comece.

## Onde ficam os dados

- `data/courses.json` é a fonte de verdade dos cursos, status, progresso, links e credenciais disponíveis.
- `data/study-sessions.json` começa com um registro em branco para o primeiro curso. Preencha a data e os minutos somente depois de uma sessão real; acrescente outros registros para novas sessões.
- `certificates/` guarda os PDFs que você escolher publicar; o README lista os arquivos automaticamente.
- `README.md` recebe uma representação gerada entre os marcadores `LEARNING-JOURNEY`.

O sistema usa apenas a biblioteca padrão do Python. Não há dependências de terceiros nem GitHub Actions que gravem commits automaticamente.

## Atualizar um curso

Edite somente o registro do curso correspondente em `data/courses.json`. Os status aceitos são `not_started`, `in_progress`, `completed`, `paused` e `unavailable`. O progresso precisa ficar entre 0 e 100; cursos concluídos precisam estar em 100%.

Exemplo de curso em andamento:

```json
{
  "status": "in_progress",
  "progress": 25,
  "start_date": "2027-01-05"
}
```

Datas usam `AAAA-MM-DD`. Duração estimada não é tempo estudado.

## Registrar uma sessão real

Preencha o primeiro objeto em `data/study-sessions.json` ou acrescente outro objeto para uma nova sessão:

```json
{
  "course_id": "google-introduction-generative-ai",
  "date": "2027-01-05",
  "minutes": 30,
  "notes": "Aulas introdutórias e anotações"
}
```

Informe minutos efetivamente estudados e a data real da sessão. O registro inicial em branco não conta como estudo; o total de horas do README é calculado apenas a partir de sessões preenchidas.

## Registrar credenciais

Uma credencial conquistada deve ter `earned: true` e `evidence_url` apontando para uma página verificável. Mantenha certificados, badges, status de aprendizagem e certificações profissionais como tipos distintos. Disponibilidade de uma credencial não significa que ela foi conquistada.

## Validar e gerar

Na raiz do repositório:

```powershell
python scripts/update_readme.py --check
python scripts/update_readme.py
python -m unittest discover -s tests
```

O gerador atualiza somente o conteúdo entre os marcadores. Se os dados não mudarem, o README não é regravado. Revise `git diff` antes de qualquer commit ou publicação.

Para exibir um PDF na seção **Certificados**, copie-o para `certificates/` e rode novamente `python scripts/update_readme.py`. O README mostra um link para cada arquivo; o GitHub abre o PDF para visualização. Revise o PDF antes: arquivos enviados a um repositório público podem expor nome, email, códigos de verificação, QR codes e assinaturas.

## Revisão das fontes

Os links e durações iniciais foram consultados em 2026-12-22 e estão registrados em `data/courses.json`. Conteúdo, preço, duração e requisitos de badge podem mudar; confira a fonte oficial antes de iniciar ou registrar uma conclusão. Onde a página não confirmou um detalhe, isso está anotado no registro do curso.
