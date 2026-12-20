import html
import json
import re
from profile_tui import ROOT, WIDTH, INSET, MONO, palette, return_glyph, text_width, slice_frame, label
from generate_featured import slices

CONTACTS = json.loads((ROOT / ".github" / "cards" / "contact.json").read_text(encoding="utf-8"))
ICONS = ROOT / "assets" / "icons"
COPY = {
    "en": {"meta": "3 CHANNELS", "cols": ("CHANNEL", "HANDLE", "USE")},
    "es": {"meta": "3 CANALES", "cols": ("CANAL", "USUARIO", "USO")},
}

HEAD_Y = 38
RULE_Y = 48.5
BAND = 32
MIDDLE_BAND = 56  # Clears a 24 pt image line at the iPhone profile width.
FIRST_CY = 70
ICON = 18
NAME_X = INSET + ICON + 10
HANDLE_X = 176
USE_X = 478
NAME_SIZE, HANDLE_SIZE = 13, 12.5


def icon(name: str, x: float, y: float, fill: str) -> str:
    raw = (ICONS / name).read_text(encoding="utf-8")
    raw = re.sub(r"<\?xml[^>]*>|<!--.*?-->", "", raw, flags=re.DOTALL).strip()
    view_box = re.search(r'viewBox="([^"]+)"', raw).group(1)
    root_fill = re.search(r'<svg[^>]*?\sfill="([^"]+)"', raw)
    inner = re.sub(r"^<svg[^>]*>|</svg>$", "", raw, flags=re.DOTALL).strip()
    inner = re.sub(r">\s+<", "><", inner)
    colour = fill if not root_fill or root_fill.group(1) == "currentColor" else root_fill.group(1)
    return f'<svg x="{x}" y="{y}" width="{ICON}" height="{ICON}" viewBox="{view_box}" fill="{colour}">{inner}</svg>'


def row(contact: dict, c: dict, lang: str, cy: float) -> str:
    use = contact[f"use_{lang}"].upper()
    return "\n  ".join([
        icon(contact["icon"], INSET, cy - ICON / 2, c["text"]),
        f'<text x="{NAME_X}" y="{cy + 4.5}" fill="{c["text"]}" font-family=\'{MONO}\' font-size="{NAME_SIZE}">{html.escape(contact["channel"])}</text>',
        f'<text x="{HANDLE_X}" y="{cy + 4.3}" fill="{c["body"]}" font-family=\'{MONO}\' font-size="{HANDLE_SIZE}">{html.escape(contact["handle"])}</text>',
        label(c, USE_X, cy + 3.7, use, role="accent"),
        return_glyph(c, cy).strip(),
    ])


def frame(c: dict, piece: int, height: float, copy: dict) -> str:
    out = slice_frame(c, piece == 0, piece == len(CONTACTS) - 1, height, copy["meta"])
    if piece == 0:
        cols = copy["cols"]
        out += "\n  " + "\n  ".join([
            label(c, INSET, HEAD_Y, cols[0]), label(c, HANDLE_X, HEAD_Y, cols[1]), label(c, USE_X, HEAD_Y, cols[2]),
            f'<path d="M{INSET} {RULE_Y}H{WIDTH - INSET}" stroke="{c["line"]}" stroke-width="1"/>',
        ])
    return out


def build(piece: int, theme: str, lang: str) -> str:
    c, copy, contact = palette(theme, lang), COPY[lang], CONTACTS[piece]
    if piece == 0:
        cy = FIRST_CY
        height = cy + BAND / 2
    elif piece == len(CONTACTS) - 1:
        cy, height = BAND / 2, BAND / 2 + ICON / 2 + (FIRST_CY - ICON / 2 - RULE_Y) + 0.5
    else:
        cy, height = MIDDLE_BAND / 2, MIDDLE_BAND
    aria = f'{contact["channel"]}: {contact["handle"]}, {contact[f"use_{lang}"]}'
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height:g}" viewBox="0 0 {WIDTH} {height:g}" preserveAspectRatio="none" role="img" aria-label="{html.escape(aria)}">
  {frame(c, piece, height, copy)}
  {row(contact, c, lang, cy)}
</svg>
"""
    assert "\u2014" not in svg and "\u00b7" not in svg
    assert text_width(contact["handle"], HANDLE_SIZE, 0) < USE_X - HANDLE_X - 12
    return svg


def generate_all() -> None:
    out = ROOT / "assets" / "cards"
    out.mkdir(exist_ok=True)
    projects = json.loads((ROOT / ".github/cards/projects.json").read_text(encoding="utf-8"))
    for theme in ("dark", "light"):
        for lang in ("en", "es"):
            for project, svg in slices(projects, theme, lang):
                (out / f"project-{project['id']}-{theme}-{lang}.svg").write_text(svg, encoding="utf-8")
            for i, contact in enumerate(CONTACTS):
                (out / f"contact-{contact['id']}-{theme}-{lang}.svg").write_text(build(i, theme, lang), encoding="utf-8")


if __name__ == "__main__":
    generate_all()
