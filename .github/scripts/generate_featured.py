import html
import json
from profile_tui import ROOT, WIDTH, INSET, MONO, SANS, LABEL_SIZE, LABEL_TRACK, palette, return_glyph, text_width, slice_frame

CARDS = ROOT / ".github" / "cards"
OWNER = next(c["url"].rstrip("/").split("/")[-1] for c in json.loads((CARDS / "contact.json").read_text(encoding="utf-8")) if c["id"] == "github")

COPY = {
    "en": {"root": "~/projects", "meta": "{} PROJECTS", "repo": "REPOSITORY", "pr": "PULL REQUEST #{}"},
    "es": {"root": "~/proyectos", "meta": "{} PROYECTOS", "repo": "REPOSITORIO", "pr": "PULL REQUEST #{}"},
}


DOT = 5
ROOT_CY = 32.5
TRUNK_FROM = 42.5
TOP_CY = 17.5
STEP = 20
DESC_DY = 23
TAIL, LAST_TAIL = 32.5, 42.5
X0 = 24.5
GROUP_X = 47
X1 = 50.5
COL_X = 560
NAME_SIZE, DESC_SIZE, PATH_SIZE, DIR_SIZE = 13.5, 13, 12.5, 12.5


def url_parts(project: dict) -> list[str]:
    return project["repo"].removeprefix("https://github.com/").split("/")


def source(project: dict, lang: str) -> tuple[str, str]:
    parts = url_parts(project)
    if len(parts) >= 4 and parts[2] == "pull":
        return "/".join(parts[:2]), COPY[lang]["pr"].format(parts[3])
    return "/".join(parts[:2]), COPY[lang]["repo"]


def grouped(projects: list[dict]) -> list[tuple[str, list[dict]]]:
    names = [p.get("group") or url_parts(p)[1] for p in projects]
    groups: dict[str, list[dict]] = {}
    for p, name in zip(projects, names):
        if "group" not in p and names.count(name) == 1 and url_parts(p)[0] == OWNER:
            name = "personal"
        groups.setdefault(name, []).append(p)
    return list(groups.items())


def dots(c: dict, d: str) -> str:
    return (f'<path d="{d}" stroke="{c["label"]}" stroke-width="1.6" stroke-linecap="round" '
            f'stroke-dasharray="0 {DOT}" fill="none"/>')


def vline(c: dict, x: float, y0: float, y1: float) -> str:

    return dots(c, f"M{x} {y0 - 0.01:g}V{y1 + 0.01:g}") if y1 >= y0 else ""


def elbow(c: dict, x: float, y: float) -> str:
    return dots(c, f"M{x} {y}H{x + 3 * DOT + 0.01:g}")


def mono(c: dict, x: float, cy: float, text: str, role: str, size: float) -> str:
    return f'<text x="{x}" y="{cy + 4.3}" fill="{c[role]}" font-family=\'{MONO}\' font-size="{size}">{html.escape(text)}</text>'


def leaf(c: dict, project: dict, lang: str, x: float, cy: float) -> list[str]:
    path, kind = source(project, lang)
    description = project[f"description_{lang}"]
    name = (f'<text x="{x}" y="{cy + 4.7}" font-family=\'{MONO}\' xml:space="preserve">'
            f'<tspan fill="{c["text"]}" font-size="{NAME_SIZE}" font-weight="700">{html.escape(project["name"])}</tspan>'
            '</text>')
    assert x + text_width(project["name"], NAME_SIZE, 0) * 1.08 < COL_X - 16, project["name"]
    assert x + len(description) * DESC_SIZE * 0.56 < COL_X - 16, description
    assert COL_X + max(text_width(path, PATH_SIZE, 0), text_width(kind, LABEL_SIZE, LABEL_TRACK)) < WIDTH - INSET - 24, path
    return [
        name,
        f'<text x="{x}" y="{cy + DESC_DY}" fill="{c["body"]}" font-family=\'{SANS}\' font-size="{DESC_SIZE}">{html.escape(description)}</text>',
        mono(c, COL_X, cy + DESC_DY / 2 - 1, path, "body", PATH_SIZE),
        return_glyph(c, cy + DESC_DY / 2 - 1).strip(),
    ]


def slices(projects: list[dict], theme: str, lang: str) -> list[tuple[dict, str]]:
    c, groups = palette(theme, lang), grouped(projects)
    nested = len(groups) > 1
    out, total = [], len(projects)
    for g, (gname, members) in enumerate(groups):
        last_group = g == len(groups) - 1
        for k, p in enumerate(members):
            first, last = not out, len(out) == total - 1
            last_leaf = k == len(members) - 1
            parts, lines = [], []
            if first:
                root = COPY[lang]["root"] + ("/" if nested else f"/{gname}/")
                parts.append(mono(c, INSET, ROOT_CY, root, "label", 12))
                trunk0, cy = TRUNK_FROM, ROOT_CY + STEP
            else:
                trunk0, cy = DOT / 2, TOP_CY
            if nested:
                if k == 0:
                    parts += [elbow(c, X0, cy), mono(c, GROUP_X, cy, f"{gname}/", "body", DIR_SIZE)]
                    lines.append(vline(c, X0, trunk0, cy))
                    trunk1, gy = cy + 10, cy
                    cy += STEP
                else:
                    trunk1, gy = DOT / 2, None
                lx = X1
            else:
                trunk1, lx = trunk0, X0
            height = cy + (LAST_TAIL if last else TAIL)
            end = height - DOT / 2
            lines += [vline(c, lx, trunk1, cy), elbow(c, lx, cy)]
            if not last_leaf:
                lines.append(vline(c, lx, cy, end))
            if nested and not last_group:
                lines.append(vline(c, X0, gy if gy is not None else DOT / 2, end))
            body = [slice_frame(c, first, last, height, COPY[lang]["meta"].format(total))] + parts + [l for l in lines if l]
            body += leaf(c, p, lang, lx + 3 * DOT + 7.5, cy)
            path, kind = source(p, lang)
            aria = f"{p['name']}: {p[f'description_{lang}']}. {path}, {kind.lower()}"
            svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height:g}" viewBox="0 0 {WIDTH} {height:g}" '
                   f'preserveAspectRatio="none" role="img" aria-label="{html.escape(aria)}">\n  ' + "\n  ".join(body) + "\n</svg>\n")
            assert "\u2014" not in svg and "\u00b7" not in svg
            assert height % DOT == 0 and (cy - DOT / 2) % DOT == 0, (height, cy)
            out.append((p, svg))
    return out
