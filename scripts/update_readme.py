from __future__ import annotations

import argparse
import json
from datetime import date
from html import escape
from pathlib import Path
from urllib.parse import quote, urlparse

ROOT = Path(__file__).resolve().parents[1]
COURSES_FILE = ROOT / "data" / "courses.json"
SESSIONS_FILE = ROOT / "data" / "study-sessions.json"
README_FILE = ROOT / "README.md"
CERTIFICATES_DIR = ROOT / "certificates"
LEARNING_CARD_FILE = ROOT / "assets" / "cartao-jornada.svg"
COURSE_TABLE_CARD_FILE = ROOT / "assets" / "tabela-jornada.svg"
START = "<!-- LEARNING-JOURNEY:START -->"
END = "<!-- LEARNING-JOURNEY:END -->"
CERTIFICATES_START = "<!-- CERTIFICATES:START -->"
CERTIFICATES_END = "<!-- CERTIFICATES:END -->"
STATUSES = {
    "not_started": "Não iniciado",
    "in_progress": "Em andamento",
    "completed": "Concluído",
    "paused": "Pausado",
    "unavailable": "Indisponível",
}


def load_json(path: Path):
    with path.open(encoding="utf-8") as stream:
        return json.load(stream)


def valid_date(value: str | None) -> bool:
    if value is None:
        return True
    try:
        date.fromisoformat(value)
    except (TypeError, ValueError):
        return False
    return True


def validate(courses: list[dict], sessions: list[dict]) -> list[str]:
    errors: list[str] = []
    identifiers = [course.get("id") for course in courses]
    orders = [course.get("order") for course in courses]
    if len(identifiers) != len(set(identifiers)):
        errors.append("Há identificadores de cursos duplicados.")
    if len(orders) != len(set(orders)):
        errors.append("Há números de ordem duplicados.")
    known_ids = set(identifiers)

    for course in courses:
        label = course.get("id", "curso sem id")
        if course.get("status") not in STATUSES:
            errors.append(f"{label}: status inválido.")
        progress = course.get("progress")
        if not isinstance(progress, int) or not 0 <= progress <= 100:
            errors.append(f"{label}: progresso deve ser um inteiro entre 0 e 100.")
        if course.get("status") == "completed" and progress != 100:
            errors.append(f"{label}: curso concluído precisa ter progresso 100.")
        duration = course.get("estimated_minutes")
        if duration is not None and (not isinstance(duration, int) or duration <= 0):
            errors.append(f"{label}: duração estimada deve ser positiva ou null.")
        for field in ("start_date", "completion_date", "last_verified"):
            if not valid_date(course.get(field)):
                errors.append(f"{label}: {field} não é uma data ISO válida.")
        parsed = urlparse(course.get("course_url", ""))
        if parsed.scheme != "https" or not parsed.netloc:
            errors.append(f"{label}: course_url precisa ser um endereço HTTPS.")
        credential = course.get("credential", {})
        if credential.get("earned") and not credential.get("evidence_url"):
            errors.append(f"{label}: credencial conquistada precisa de evidence_url.")

    for index, session in enumerate(sessions, start=1):
        if session.get("course_id") not in known_ids:
            errors.append(f"Sessão {index}: curso não existe na lista.")
            continue
        if session.get("date") is None and session.get("minutes") is None and not session.get("notes"):
            continue
        if not valid_date(session.get("date")) or not session.get("date"):
            errors.append(f"Sessão {index}: data inválida ou ausente.")
        minutes = session.get("minutes")
        if not isinstance(minutes, int) or minutes <= 0:
            errors.append(f"Sessão {index}: minutes precisa ser um inteiro positivo.")
    return errors


def render_section(courses: list[dict], sessions: list[dict]) -> str:
    available_courses = [c for c in courses if c["status"] != "unavailable"]
    completed = sum(c["status"] == "completed" for c in available_courses)
    denominator = len(available_courses)
    percent = round(completed * 100 / denominator) if denominator else 0
    in_progress = [c for c in courses if c["status"] == "in_progress"]
    next_course = next((c for c in courses if c["status"] == "not_started"), None)
    current = in_progress[0] if in_progress else next_course
    total_minutes = sum(session.get("minutes") or 0 for session in sessions)
    hours, minutes = divmod(total_minutes, 60)
    hours_label = f"{hours} h" + (f" {minutes} min" if minutes else "")

    lines = [
        f"**Progresso:** {completed}/{denominator} cursos concluídos ({percent}%).",
        f"**Em andamento:** {len(in_progress)} · **Horas registradas em sessões:** {hours_label}.",
    ]
    if current:
        label = "Curso atual" if in_progress else "Próximo curso"
        lines.append(f"**{label}:** [{current['name']}]({current['course_url']}).")
    lines.extend([
        "",
        '<p align="center"><img src="assets/tabela-jornada.svg" width="100%" alt="Tabela visual com os cursos, instituições, estado e progresso da jornada." /></p>',
    ])
    earned = [c for c in courses if c.get("credential", {}).get("earned")]
    lines.extend(["", "**Credenciais registradas:**"])
    if earned:
        lines.extend(f"- {c['credential']['type']} — [{c['name']}]({c['credential']['evidence_url']})" for c in earned)
    else:
        lines.append("- Ainda não registrei credenciais conquistadas nesta trilha.")
    return "\n".join(lines)


def render_course_table_card(courses: list[dict]) -> str:
    ordered = sorted(courses, key=lambda item: item["order"])
    height = 150 + len(ordered) * 42
    rows: list[str] = []
    for index, course in enumerate(ordered):
        y = 146 + index * 42
        background = "#111115" if index % 2 == 0 else "#171419"
        rows.extend([
            f'  <rect x="20" y="{y}" width="1060" height="42" fill="{background}"/>',
            f'  <text class="cell muted" x="38" y="{y + 27}">{course["order"]}</text>',
            f'  <text class="cell" x="86" y="{y + 27}">{escape(course["name"])}</text>',
            f'  <text class="cell muted" x="525" y="{y + 27}">{escape(course["provider"])}</text>',
            f'  <text class="cell" x="790" y="{y + 27}">{escape(STATUSES[course["status"]])}</text>',
            f'  <text class="cell progress" x="1018" y="{y + 27}" text-anchor="end">{course["progress"]}%</text>',
            f'  <path d="M 30 {y + 41.5} H 1070" stroke="#6E0A0E" stroke-opacity=".55"/>',
        ])
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="{height}" viewBox="0 0 1100 {height}" role="img" aria-labelledby="title description">
  <title id="title">Tabela visual da jornada de estudos</title>
  <desc id="description">{len(ordered)} cursos organizados por nome, instituição, estado e progresso. Os links ficam na tabela em texto expansível do README.</desc>
  <defs>
    <linearGradient id="realce" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#B8141A"/><stop offset="1" stop-color="#6E0A0E"/></linearGradient>
    <style>
      .heading {{ font-family: Inter, ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif; fill: #F2F4F7; font-size: 23px; font-weight: 750; }}
      .subheading {{ font-family: Inter, ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif; fill: #7D828A; font-size: 13px; }}
      .column {{ font-family: Inter, ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif; fill: #F2F4F7; font-size: 15px; font-weight: 700; letter-spacing: .4px; }}
      .cell {{ font-family: Inter, ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif; fill: #F2F4F7; font-size: 18px; }}
      .muted {{ fill: #7D828A; }}
      .progress {{ font-weight: 700; }}
    </style>
  </defs>
  <rect x="2" y="2" width="1096" height="{height - 4}" rx="20" fill="#111115" stroke="#6E0A0E" stroke-width="2"/>
  <rect x="22" y="22" width="1056" height="3" rx="2" fill="url(#realce)"/>
  <text class="heading" x="38" y="62">Cursos da minha jornada</text>
  <text class="subheading" x="39" y="84">Estado e progresso registrados por mim</text>
  <rect x="20" y="101" width="1060" height="45" fill="#6E0A0E"/>
  <text class="column" x="38" y="129">#</text>
  <text class="column" x="86" y="129">CURSO</text>
  <text class="column" x="525" y="129">INSTITUIÇÃO</text>
  <text class="column" x="790" y="129">ESTADO</text>
  <text class="column" x="1018" y="129" text-anchor="end">PROGRESSO</text>
{chr(10).join(rows)}
</svg>'''


def render_learning_card(courses: list[dict], sessions: list[dict]) -> str:
    available_courses = [course for course in courses if course["status"] != "unavailable"]
    completed = sum(course["status"] == "completed" for course in available_courses)
    denominator = len(available_courses)
    percent = round(completed * 100 / denominator) if denominator else 0
    progress_width = round(226 * percent / 100)
    in_progress = [course for course in courses if course["status"] == "in_progress"]
    next_course = next((course for course in courses if course["status"] == "not_started"), None)
    current = in_progress[0] if in_progress else next_course
    total_minutes = sum(session.get("minutes") or 0 for session in sessions)
    hours, minutes = divmod(total_minutes, 60)
    if hours:
        time_label = f"{hours} h" + (f" {minutes} min" if minutes else "")
    else:
        time_label = f"{minutes} min"
    course_label = escape(current["name"]) if current else "Trilha concluída"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="270" viewBox="0 0 900 270" role="img" aria-labelledby="title description">
  <title id="title">Resumo da jornada de estudos</title>
  <desc id="description">{completed} de {denominator} cursos concluídos, {percent} por cento de progresso, {escape(time_label)} registrados e próximo curso {course_label}.</desc>
  <defs>
    <linearGradient id="fundo" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#111115"/><stop offset="1" stop-color="#111115"/></linearGradient>
    <linearGradient id="realce" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#B8141A"/><stop offset="1" stop-color="#6E0A0E"/></linearGradient>
    <style>
      .texto {{ font-family: Inter, ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif; }}
      .rotulo {{ fill: #7D828A; font-size: 13px; font-weight: 650; letter-spacing: 1px; }}
      .numero {{ fill: #F2F4F7; font-size: 31px; font-weight: 750; }}
      .caixa {{ fill: #111115; stroke: #6E0A0E; stroke-width: 1.2; }}
    </style>
  </defs>
  <rect x="2" y="2" width="896" height="266" rx="24" fill="url(#fundo)" stroke="#6E0A0E" stroke-width="2"/>
  <rect x="26" y="25" width="848" height="3" rx="2" fill="url(#realce)"/>
  <text class="texto" x="42" y="62" fill="#F2F4F7" font-size="23" font-weight="750">Minha jornada de estudos</text>
  <text class="texto" x="43" y="84" fill="#7D828A" font-size="13">Primeira jornada · 12/2026–02/2027</text>
  <g class="texto">
    <rect class="caixa" x="30" y="103" width="264" height="95" rx="16"/>
    <text class="rotulo" x="49" y="130">CURSOS CONCLUÍDOS</text>
    <text class="numero" x="49" y="166">{completed} / {denominator}</text>
    <rect x="49" y="181" width="226" height="5" rx="3" fill="#6E0A0E"/>
    <rect x="49" y="181" width="{progress_width}" height="5" rx="3" fill="url(#realce)"/>
    <rect class="caixa" x="318" y="103" width="264" height="95" rx="16"/>
    <text class="rotulo" x="337" y="130">PROGRESSO</text>
    <text class="numero" x="337" y="166">{percent}%</text>
    <rect x="337" y="181" width="226" height="5" rx="3" fill="#6E0A0E"/>
    <rect x="337" y="181" width="{progress_width}" height="5" rx="3" fill="url(#realce)"/>
    <rect class="caixa" x="606" y="103" width="264" height="95" rx="16"/>
    <text class="rotulo" x="625" y="130">TEMPO REGISTRADO</text>
    <text class="numero" x="625" y="166">{escape(time_label)}</text>
    <rect x="625" y="181" width="226" height="5" rx="3" fill="url(#realce)"/>
  </g>
  <text class="texto" x="42" y="229" fill="#7D828A" font-size="13" font-weight="650">{"CURSO ATUAL" if in_progress else "PRÓXIMO CURSO" if current else "STATUS"}</text>
  <text class="texto" x="42" y="251" fill="#F2F4F7" font-size="17" font-weight="650">{course_label}</text>
</svg>'''


def replace_marked_section(
    readme: str,
    rendered: str,
    start_marker: str = START,
    end_marker: str = END,
) -> str:
    if readme.count(start_marker) != 1 or readme.count(end_marker) != 1:
        raise ValueError(f"README precisa conter exatamente um par de marcadores: {start_marker}.")
    start = readme.index(start_marker) + len(start_marker)
    end = readme.index(end_marker)
    if end < start:
        raise ValueError(f"Marcadores estão fora de ordem: {start_marker}.")
    return readme[:start] + "\n" + rendered + "\n" + readme[end:]


def render_certificate_section(pdf_paths: list[Path] | None = None) -> str:
    if pdf_paths is None:
        pdf_paths = list(CERTIFICATES_DIR.glob("*.pdf"))
    pdf_paths = sorted(pdf_paths, key=lambda path: path.name.casefold())
    if not pdf_paths:
        return "- Ainda não publiquei certificados em PDF."
    lines = []
    for path in pdf_paths:
        relative = path.relative_to(ROOT).as_posix()
        url = quote(relative, safe="/")
        label = path.stem.replace("\\", "\\\\")
        for character in "[]()":
            label = label.replace(character, "\\" + character)
        lines.append(f"- [{label}]({url})")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Valida os dados e gera a seção de jornada de estudos do README.")
    parser.add_argument("--check", action="store_true", help="validar sem gravar o README")
    args = parser.parse_args()
    courses = load_json(COURSES_FILE)
    sessions = load_json(SESSIONS_FILE)
    errors = validate(courses, sessions)
    if errors:
        print("Dados inválidos:")
        for error in errors:
            print(f"- {error}")
        return 1
    if args.check:
        print(f"Dados válidos: {len(courses)} cursos, {len(sessions)} sessões.")
        return 0
    original = README_FILE.read_text(encoding="utf-8")
    updated = replace_marked_section(original, render_section(courses, sessions))
    updated = replace_marked_section(
        updated,
        render_certificate_section(),
        CERTIFICATES_START,
        CERTIFICATES_END,
    )
    learning_card = render_learning_card(courses, sessions)
    course_table_card = render_course_table_card(courses)
    for path, content in (
        (LEARNING_CARD_FILE, learning_card),
        (COURSE_TABLE_CARD_FILE, course_table_card),
    ):
        if not path.exists() or path.read_text(encoding="utf-8") != content:
            path.write_text(content + "\n", encoding="utf-8", newline="\n")
            print(f"Cartão SVG atualizado: {path.relative_to(ROOT).as_posix()}.")
    if updated != original:
        README_FILE.write_text(updated, encoding="utf-8", newline="\n")
        print("Seção de jornada de estudos atualizada.")
    else:
        print("README já está atualizado; nenhuma alteração feita.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
