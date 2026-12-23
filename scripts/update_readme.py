from __future__ import annotations

import argparse
import json
from datetime import date
from pathlib import Path
from urllib.parse import quote, urlparse

ROOT = Path(__file__).resolve().parents[1]
COURSES_FILE = ROOT / "data" / "courses.json"
SESSIONS_FILE = ROOT / "data" / "study-sessions.json"
README_FILE = ROOT / "README.md"
CERTIFICATES_DIR = ROOT / "certificates"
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
        "| # | Curso | Instituição | Estado | Progresso |",
        "|---:|---|---|---|---:|",
    ])
    for course in sorted(courses, key=lambda item: item["order"]):
        lines.append(
            f"| {course['order']} | [{course['name']}]({course['course_url']}) | "
            f"{course['provider']} | {STATUSES[course['status']]} | {course['progress']}% |"
        )

    earned = [c for c in courses if c.get("credential", {}).get("earned")]
    lines.extend(["", "**Credenciais registradas:**"])
    if earned:
        lines.extend(f"- {c['credential']['type']} — [{c['name']}]({c['credential']['evidence_url']})" for c in earned)
    else:
        lines.append("- Ainda não registrei credenciais conquistadas nesta trilha.")
    return "\n".join(lines)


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
    if updated != original:
        README_FILE.write_text(updated, encoding="utf-8", newline="\n")
        print("Seção de jornada de estudos atualizada.")
    else:
        print("README já está atualizado; nenhuma alteração feita.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
