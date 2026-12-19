import datetime as dt
import json
import os
from profile_tui import ROOT, WIDTH, INSET, BORDER_Y, MONO, SANS, THEMES, esc, palette, panel, return_glyph

OUTPUT_DIR = ROOT / "assets" / "spotlight"
META_FILE = ROOT / ".github" / "spotlight" / "current.json"
PROJECTS_FILE = ROOT / ".github" / "spotlight" / "projects.json"
HEIGHT = 86
NAME_SIZE, BODY_SIZE, STAT_SIZE = 14, 13, 12
LINE_LEAD, DESC_LEAD, TECH_LEAD = 22, 19, 18
SANS_ADVANCE = {14: 0.6, 13: 0.53}
COL_X, RULE_X = 580, 560
LEFT_W = RULE_X - INSET - 20
TECH_CHARS = 24

COPY = {
    "es": {"pick": "SELECCIÓN ACTUAL", "action": "ABRIR REPOSITORIO", "aria": "Proyecto semanal"},
    "en": {"pick": "CURRENT PICK", "action": "OPEN REPOSITORY", "aria": "Weekly project"},
}


def short_repo(url: str) -> str:
    path = url.replace("https://github.com/", "").replace("http://github.com/", "")
    if "/tree/" in path:
        repo, branch = path.split("/tree/", 1)
        return f"{repo} @ {branch}"
    return path


def fit(text: str, size: int, width: float = LEFT_W) -> str:
    max_chars = int(width // (size * SANS_ADVANCE[size]))
    text = " ".join(text.split())
    if len(text) <= max_chars:
        return text
    cut = text[: max_chars - 1]
    cut = cut[: cut.rfind(" ")] if " " in cut else cut
    return cut.rstrip(" ,.;:") + "…"


def balance(text: str, size: int, width: float = LEFT_W) -> list[str]:
    max_chars = int(width // (size * SANS_ADVANCE[size]))
    words = " ".join(text.split()).split(" ")
    if len(" ".join(words)) <= max_chars:
        return [" ".join(words)]
    splits = [(" ".join(words[:i]), " ".join(words[i:])) for i in range(1, len(words))]
    lines = list(min(splits, key=lambda pair: max(len(pair[0]), len(pair[1]))))
    assert max(map(len, lines)) <= max_chars, f"description too long for two lines: {text!r}"
    return lines


def clip(text: str, max_chars: int) -> str:
    return text if len(text) <= max_chars else text[: max_chars - 1].rstrip() + "…"


def build_svg(project: dict, week: int, theme: str, lang: str) -> str:
    c = palette(theme, lang)
    copy = COPY[lang]
    name = fit(project.get("name", ""), NAME_SIZE)
    description = project.get(f"description_{lang}", project.get("description", ""))
    lines = balance(description, BODY_SIZE)
    extra = (len(lines) - 1) * DESC_LEAD
    repo = short_repo(project.get("repo", ""))
    tech_items = project.get("tech") if isinstance(project.get("tech"), list) else []
    stat = " / ".join(item["label"] for item in tech_items if item.get("label"))
    week_token = f"W{week:02d}"

    height = HEIGHT + extra
    mid = (BORDER_Y + height - 0.5) / 2

    name_y = mid - (LINE_LEAD + extra - 0.7 * NAME_SIZE) / 2 + 0.5
    x, anchor = ((INSET + RULE_X - 20) / 2, "middle")
    labels = [clip(item["label"], TECH_CHARS) for item in tech_items if item.get("label")]
    rows = labels[:2] + [f"+{len(labels) - 2}"] if len(labels) > 3 else labels
    tech = "\n".join(
        f'  <text x="{COL_X}" y="{mid + 4 + (i - (len(rows) - 1) / 2) * TECH_LEAD:g}" fill="{c["label"]}" font-family=\'{MONO}\' font-size="{STAT_SIZE}" letter-spacing="0.2">{esc(row)}</text>'
        for i, row in enumerate(rows)
    )
    body = "\n".join(
        f'  <text x="{x:g}" y="{name_y + LINE_LEAD + i * DESC_LEAD:g}" text-anchor="{anchor}" fill="{c["body"]}" font-family=\'{SANS}\' font-size="{BODY_SIZE}">{esc(text)}</text>'
        for i, text in enumerate(lines)
    )
    aria = f"{copy['aria']} {week_token}, {copy['pick']}: {project.get('name', '')}. {description} {stat}. {repo}, {copy['action']}"
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" viewBox="0 0 {WIDTH} {height}" role="img" aria-label="{esc(aria)}">
{panel(c, copy['pick'], height - 0.5, week_token, suffix=f"  {repo}")}
  <text x="{x:g}" y="{name_y:g}" text-anchor="{anchor}" fill="{c['text']}" font-family='{SANS}' font-size="{NAME_SIZE}" font-weight="600">{esc(name)}</text>
{body}
  <path d="M{RULE_X} {mid - 24:g}V{mid + 24:g}" stroke="{c['line']}" stroke-width="1"/>
{tech}
{return_glyph(c, mid)}
</svg>
"""
    assert "\u2014" not in svg and "\u00b7" not in svg
    return svg


def select_project(projects: list[dict], week: int) -> tuple[int, dict]:
    manual = os.getenv("SPOTLIGHT_INDEX", "").strip()
    pinned_id = os.getenv("SPOTLIGHT_PINNED_ID", "").strip()
    if pinned_id:
        try:
            index = next(i for i, project in enumerate(projects) if project.get("id") == pinned_id)
        except StopIteration as error:
            raise RuntimeError(f"Pinned project id not found: {pinned_id}") from error
    elif manual:
        index = max(0, min(len(projects) - 1, int(manual)))
    else:
        index = (week - 1) % len(projects)
    return index, projects[index]


def main() -> None:
    if not PROJECTS_FILE.exists():
        raise FileNotFoundError(f"Missing projects file: {PROJECTS_FILE}")
    projects = json.loads(PROJECTS_FILE.read_text(encoding="utf-8"))
    if not isinstance(projects, list) or not projects:
        raise RuntimeError("projects.json must contain a non-empty array")

    week = dt.date.today().isocalendar().week
    index, project = select_project(projects, week)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    META_FILE.parent.mkdir(parents=True, exist_ok=True)

    for theme in THEMES:
        for lang in ("es", "en"):
            svg = build_svg(project=project, week=week, theme=theme, lang=lang)
            (OUTPUT_DIR / f"current-{theme}-{lang}.svg").write_text(svg, encoding="utf-8")

    meta = {
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "iso_week": week,
        "index": index,
        "project": project,
    }
    META_FILE.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
