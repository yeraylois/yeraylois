import html
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WIDTH = 840
INSET = 20
STROKE = 1
RADIUS = 4
BORDER_Y = 10.5
MONO_ADVANCE = 0.605
LABEL_SIZE, LABEL_TRACK = 10.5, 0.9

MONO = 'ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, "Liberation Mono", monospace'
SANS = '-apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif'

BG = {"dark": "#0d1117", "light": "#ffffff"}
PRIMER = {
    "dark": {"text": "#f0f6fc", "body": "#c9d1d9", "label": "#9198a1"},
    "light": {"text": "#1f2328", "body": "#424a53", "label": "#59636e"},
}

COLOURS = {
    ("en", "dark"): {**PRIMER["dark"], "accent": "#9be9a8", "line": "#24352a"},
    ("en", "light"): {**PRIMER["light"], "accent": "#5c6bc0", "line": "#d9dcf0"},
    ("es", "dark"): {**PRIMER["dark"], "accent": "#d97757", "line": "#3a2a24"},
    ("es", "light"): {**PRIMER["light"], "accent": "#b4532f", "line": "#ecd9d1"},
}
THEMES = ("dark", "light")
def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def luminance(hex_colour: str) -> float:
    channels = [int(hex_colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(a: str, b: str) -> float:
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def text_width(text: str, size: float, tracking: float) -> float:
    return len(text) * (size * MONO_ADVANCE + tracking)


def label(c: dict, x: float, y: float, text: str, anchor: str = "start", role: str = "label") -> str:
    return (
        f'<text x="{x:.1f}" y="{y}" text-anchor="{anchor}" fill="{c[role]}" font-family=\'{MONO}\' '
        f'font-size="{LABEL_SIZE}" letter-spacing="{LABEL_TRACK}">{html.escape(text)}</text>'
    )


def palette(theme: str, lang: str) -> dict:
    c = COLOURS[(lang, theme)]
    for role in ("text", "body", "label", "accent"):
        assert contrast(c[role], BG[theme]) >= 4.5, (theme, lang, role)
    return c


def top_border(c: dict, meta: str, title: str = "", suffix: str = "") -> str:
    top, left, right, r = BORDER_Y, 0.5, WIDTH - 0.5, RADIUS
    pad = 5
    size, track = LABEL_SIZE, LABEL_TRACK
    pre, post = "[ ", " ]"
    spans = (f'<tspan fill="{c["label"]}">{pre}</tspan>' if title else "")
    spans += f'<tspan fill="{c["accent"]}" font-weight="600">{esc(title)}</tspan>' if title else ""
    spans += f'<tspan fill="{c["label"]}">{esc(suffix)}{post}</tspan>' if title else ""

    y, meta_y = top + 3.6, top + 3.7
    l0, l1 = INSET - pad, INSET + text_width(pre + title + suffix + post, size, track) + pad
    r0, r1 = WIDTH - INSET - text_width(meta, LABEL_SIZE, LABEL_TRACK) - pad, WIDTH - INSET + pad
    edge = (f"M{left + r} {top}H{r0:.1f}" if not title else f"M{left + r} {top}H{l0:.1f}M{l1:.1f} {top}H{r0:.1f}") + f"M{r1:.1f} {top}H{right - r}"
    return (f'<g stroke="{c["line"]}" stroke-width="{STROKE}" fill="none"><path d="{edge}"/></g>\n'
            f'  <text x="{INSET}" y="{y}" font-family=\'{MONO}\' font-size="{size}" letter-spacing="{track}" xml:space="preserve">{spans}</text>\n'
            f'  <text x="{WIDTH - INSET}" y="{meta_y}" text-anchor="end" fill="{c["label"]}" font-family=\'{MONO}\' font-size="{LABEL_SIZE}" letter-spacing="{LABEL_TRACK}">{esc(meta)}</text>')


def sides(c: dict, bottom: float) -> str:
    top, left, right, r = BORDER_Y, 0.5, WIDTH - 0.5, RADIUS
    return (f'<path d="M{left + r} {top}A{r} {r} 0 0 0 {left} {top + r}V{bottom - r}A{r} {r} 0 0 0 {left + r} {bottom}'
            f'H{right - r}A{r} {r} 0 0 0 {right} {bottom - r}V{top + r}A{r} {r} 0 0 0 {right - r} {top}" '
            f'stroke="{c["line"]}" stroke-width="{STROKE}" fill="none"/>')


def panel(c: dict, meta: str, bottom: float, title: str = "", suffix: str = "") -> str:
    return "  " + sides(c, bottom) + "\n  " + top_border(c, meta, title, suffix)


def return_glyph(c: dict, cy: float) -> str:
    gx = WIDTH - INSET - 4.7
    return (f'  <path d="M{gx + 4:.1f} {cy - 4}V{cy + 1}H{gx - 4.5:.1f}M{gx - 1.5:.1f} {cy - 2}L{gx - 4.5:.1f} {cy + 1}L{gx - 1.5:.1f} {cy + 4}" '
            f'stroke="{c["accent"]}" stroke-width="1.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')


def slice_frame(c: dict, first: bool, last: bool, height: float, meta: str) -> str:
    left, right, r, cut = 0.5, WIDTH - 0.5, RADIUS, 3
    top_y = BORDER_Y if first else cut
    bottom = height - 0.5
    lt = f"M{left + r} {top_y}A{r} {r} 0 0 0 {left} {top_y + r}" if first else f"M{left} {top_y}"
    rt = f"V{top_y + r}A{r} {r} 0 0 0 {right - r} {top_y}" if first else f"V{top_y}"
    if last:
        d = f"{lt}V{bottom - r}A{r} {r} 0 0 0 {left + r} {bottom}H{right - r}A{r} {r} 0 0 0 {right} {bottom - r}{rt}"
    else:
        d = f"{lt}V{height - cut}M{right} {height - cut}{rt}"
    out = f'<path d="{d}" stroke="{c["line"]}" stroke-width="{STROKE}" fill="none"/>'
    return out + ("\n  " + top_border(c, meta) if first else "")
