#!/usr/bin/env python3
"""
/*************************************************************
 *   PROJECT : YERAYLOIS GITHUB PROFILE                      *
 *   FILE    : .github/scripts/generate_stack.py             *
 *   AUTHOR  : Yeray Lois Sanchez                            *
 *   EMAIL   : yerayloissanchez@gmail.com                    *
 *************************************************************/
"""

import base64
import html
import json
import re
from profile_tui import ROOT, WIDTH, MONO, MONO_ADVANCE, INSET, LABEL_SIZE, LABEL_TRACK, palette, panel, text_width, label

PROJECT = "YERAYLOIS GITHUB PROFILE"
AUTHOR = "Yeray Lois Sanchez"
EMAIL = "yerayloissanchez@gmail.com"
BANNER_WIDTH = 61

ICONS_DIR = ROOT / "assets" / "icons" / "catalog"
TECH_YAML = ROOT / "assets" / "tech_icons.yml"
STACK_DATA = ROOT / "assets" / "stack" / "recent.json"

TECH_COLORS = {
    "bash": "#4EAA25",
    "c": "#555555",
    "git": "#F05032",
    "python": "#3572A5",
    "docker": "#2496ED",
    "ansible": "#EE0000",
    "angular": "#DD0031",
    "typescript": "#3178C6",
    "javascript": "#F7DF1E",
    "java": "#007396",
    "go": "#00ADD8",
    "rust": "#DEA584",
    "html": "#E34F26",
    "css": "#1572B6",
    "kubernetes": "#326CE5",
    "terraform": "#7B42BC",
    "nginx": "#009639",
    "postgresql": "#336791",
    "mysql": "#4479A1",
    "mongodb": "#47A248",
    "redis": "#DC382D",
    "sqlite": "#0F80CC",
    "react": "#61DAFB",
    "vue": "#4FC08D",
    "nodejs": "#339933",
    "django": "#092E20",
    "flask": "#000000",
    "fastapi": "#009688",
    "spring": "#6DB33F",
    "express": "#404040",
    "laravel": "#FF2D20",
    "rails": "#CC0000",
    "flutter": "#02569B",
    "ionic": "#3880FF",
    "electron": "#47848F",
    "tauri": "#24C8D8",
    "qt": "#41CD52",
    "gtk": "#7FE719",
    "aws": "#FF9900",
    "azure": "#0078D4",
    "gcp": "#4285F4",
    "firebase": "#FFCA28",
    "heroku": "#430098",
    "netlify": "#00C7B7",
    "vercel": "#000000",
    "prometheus": "#E6522C",
    "grafana": "#F46800",
    "jenkins": "#D24939",
    "githubactions": "#2088FF",
    "gitlabci": "#FCA121",
    "circleci": "#343434",
    "vagrant": "#1563FF",
    "pulumi": "#8A3391",
    "helm": "#0F1689",
    "argocd": "#EF7B4D",
    "linux": "#FCC624",
    "ubuntu": "#E95420",
    "debian": "#A81D33",
    "arch": "#1793D1",
    "fedora": "#294172",
    "vim": "#019733",
    "neovim": "#57A143",
    "vscode": "#007ACC",
    "intellij": "#000000",
    "cmake": "#064F8C",
    "make": "#A42E00",
    "ninja": "#000000",
    "bazel": "#43A047",
    "meson": "#000000",
    "latex": "#008080",
    "markdown": "#000000",
    "yaml": "#CB171E",
    "json": "#000000",
    "xml": "#FF6600",
    "toml": "#9C4121",
    "regex": "#000000",
    "unity": "#000000",
    "unrealengine": "#0E1128",
    "godot": "#478CBF",
    "bevy": "#232326",
    "opengl": "#5586A4",
    "vulkan": "#AC162C",
    "directx": "#0078D7",
    "webgl": "#990000",
    "threejs": "#000000",
    "blender": "#E87D0D",
    "sdl": "#000000",
    "glfw": "#000000",
    "sfml": "#8CC445",
}


def make_banner_line(content: str) -> str:
    inner = f"*   {content}"
    pad = BANNER_WIDTH - len(inner) - 1
    return inner + " " * pad + "*"


def build_svg_banner(rel_path: str) -> str:
    lines = [
        "<!--",
        "*" * BANNER_WIDTH,
        make_banner_line(f"PROJECT : {PROJECT}"),
        make_banner_line(f"FILE    : {rel_path}"),
        make_banner_line(f"AUTHOR  : {AUTHOR}"),
        make_banner_line(f"EMAIL   : {EMAIL}"),
        "*" * BANNER_WIDTH,
        "-->",
    ]
    return "\n".join(lines) + "\n"


def load_tech_icons() -> tuple[dict[str, str], str]:
    try:
        import yaml
        data = yaml.safe_load(TECH_YAML.read_text(encoding="utf-8"))
        return data.get("icons", {}), data.get("fallback", "")
    except Exception:
        return {}, ""


def is_badge_svg(svg_text: str) -> bool:
    normalized = svg_text.lower()
    return (
        'shape-rendering="crispedges"' in normalized
        and "textlength=" in normalized
    )


def embed_local_icon(rel_path: str, fill_color: str | None = None) -> str:
    icon_path = ROOT / rel_path
    if not icon_path.exists():
        return ""
    svg_text = icon_path.read_text(encoding="utf-8")
    if is_badge_svg(svg_text):
        return ""

    svg_text = re.sub(r"^\s*<\?xml[^>]*>\s*", "", svg_text)
    svg_text = re.sub(r"^\s*<!--.*?-->\s*", "", svg_text, flags=re.DOTALL)
    if fill_color:
        svg_text = svg_text.replace('fill="currentColor"', f'fill="{fill_color}"')
        svg_text = svg_text.replace('fill="#000000"', f'fill="{fill_color}"')
    data = base64.b64encode(svg_text.encode("utf-8")).decode()
    return f"data:image/svg+xml;base64,{data}"


def get_icon_base64(tech_name: str, icons_map: dict[str, str]) -> str:
    tech_lower = tech_name.lower()
    icon_path = icons_map.get(tech_name, "")
    if not icon_path:
        for key, path in icons_map.items():
            if key.lower() == tech_lower:
                icon_path = path
                break
    if not icon_path or icon_path.startswith(("http://", "https://")):
        return ""
    return embed_local_icon(icon_path.removeprefix("./"))


def build_icon_element(tech: str, x: int, y: int, size: int, icons_map: dict[str, str]) -> str:
    href = get_icon_base64(tech, icons_map)
    if href:
        return f'<image x="{x}" y="{y}" width="{size}" height="{size}" href="{href}"/>'
    color = TECH_COLORS.get(tech.lower(), "#8b949e")
    cx = x + size // 2
    cy = y + size // 2
    r = size // 2
    node_r = max(2, size // 12)
    return (
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}"/>'
        f'<path d="M{cx - 8} {cy + 6}L{cx} {cy - 7}L{cx + 8} {cy + 6}Z" '
        f'fill="none" stroke="#ffffff" stroke-width="2" stroke-linejoin="round"/>'
        f'<circle cx="{cx - 8}" cy="{cy + 6}" r="{node_r}" fill="#ffffff"/>'
        f'<circle cx="{cx}" cy="{cy - 7}" r="{node_r}" fill="#ffffff"/>'
        f'<circle cx="{cx + 8}" cy="{cy + 6}" r="{node_r}" fill="#ffffff"/>'
    )


COPY = {
    "en": {"count": "{n} PACKAGES", "name": "PACKAGE", "status": "STATUS", "recent": "CURRENT", "loved": "CORE"},
    "es": {"count": "{n} PAQUETES", "name": "PAQUETE", "status": "ESTADO", "recent": "ACTUAL", "loved": "BASE"},
}

NAME_SIZE = 13
COLUMNS = 3
GUTTER = 40
HEAD_Y = 38
RULE_Y = 48.5
FIRST_Y = 74
PITCH = 30
ROW_ICON = 18


def column_x(index: int) -> tuple[float, float]:
    width = (WIDTH - 2 * INSET - (COLUMNS - 1) * GUTTER) / COLUMNS
    x0 = INSET + index * (width + GUTTER)
    return x0, x0 + width


def build_listing(entries: list[tuple[str, str]], icons_map: dict[str, str], c: dict, copy: dict) -> tuple[str, float]:
    rows = max(1, -(-len(entries) // COLUMNS))
    parts = []
    for col in range(COLUMNS):
        x0, x1 = column_x(col)
        parts.append(label(c, x0, HEAD_Y, copy["name"]))
        parts.append(label(c, x1, HEAD_Y, copy["status"], "end"))
    parts.append(f'<path d="M{INSET} {RULE_Y}H{WIDTH - INSET}" stroke="{c["line"]}" stroke-width="1"/>')
    for index, (tech, status) in enumerate(entries):
        col, row = divmod(index, rows)
        x0, x1 = column_x(col)
        y = FIRST_Y + row * PITCH
        name_room = x1 - x0 - ROW_ICON - 10 - text_width(status, LABEL_SIZE, LABEL_TRACK) - 12
        name = tech.lower()
        max_chars = int(name_room // (NAME_SIZE * MONO_ADVANCE))
        if len(name) > max_chars:
            name = name[: max_chars - 1] + "\u2026"
        parts.append(build_icon_element(tech, int(x0), int(y - 4.5 - ROW_ICON / 2), ROW_ICON, icons_map))
        parts.append(
            f'<text x="{x0 + ROW_ICON + 10:.1f}" y="{y}" fill="{c["text"]}" font-family=\'{MONO}\' '
            f'font-size="{NAME_SIZE}">{html.escape(name)}</text>'
        )
        parts.append(label(c, x1, y - 0.5, status, "end", "accent"))
    last = FIRST_Y + (rows - 1) * PITCH
    for col in range(1, COLUMNS):
        gx = column_x(col)[0] - GUTTER / 2
        parts.append(f'<path d="M{gx:.1f} {RULE_Y + 8}V{last + 4.5}" stroke="{c["line"]}" stroke-width="1"/>')

    height = last + 4.5 + (FIRST_Y - 13.5 - RULE_Y) + 0.5
    return "\n  ".join(parts), height


def build_svg(recent: list[str], loved: list[str], icons_map: dict[str, str], theme: str, lang: str = "es") -> str:
    c, copy = palette(theme, lang), COPY[lang]
    entries = [(t, copy["recent"]) for t in recent] + [(t, copy["loved"]) for t in loved]
    listing, height = build_listing(entries, icons_map, c, copy)
    frame = panel(c, copy["count"].format(n=len(entries)), height - 0.5).strip()
    aria = f'Tech stack. {copy["recent"].capitalize()}: {", ".join(recent)}. {copy["loved"].capitalize()}: {", ".join(loved)}.'
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height:g}" viewBox="0 0 {WIDTH} {height:g}" role="img" aria-label="{html.escape(aria)}">
  {frame}
  {listing}
</svg>
"""
    assert "\u2014" not in svg and "\u00b7" not in svg
    return build_svg_banner(f"assets/stack/stack-{theme}-{lang}.svg") + svg


def generate_all(recent: list[str] | None = None, loved: list[str] | None = None, icons_map: dict[str, str] | None = None) -> None:
    output_dir = STACK_DATA.parent
    output_dir.mkdir(parents=True, exist_ok=True)

    if icons_map is None:
        icons_map, _ = load_tech_icons()

    if recent is None or loved is None:
        if STACK_DATA.exists():
            data = json.loads(STACK_DATA.read_text(encoding="utf-8"))
            if recent is None:
                recent = data.get("recent", ["Python", "Docker", "Ansible"])
            if loved is None:
                loved = data.get("loved", ["Bash", "C", "Git"])
        else:
            if recent is None:
                recent = ["Python", "Docker", "Ansible"]
            if loved is None:
                loved = ["Bash", "C", "Git"]

    for theme in ("dark", "light"):
        for lang in ("es", "en"):
            svg = build_svg(recent, loved, icons_map, theme, lang)
            out = output_dir / f"stack-{theme}-{lang}.svg"
            out.write_text(svg, encoding="utf-8")

    print(f"Generated stack SVGs in {output_dir}")


if __name__ == "__main__":
    generate_all()
