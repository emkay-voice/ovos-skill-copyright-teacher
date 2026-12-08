"""The board: teacher-core's lines, with the licence drawn under them as
badges – our own drawings, one per mark, in Emkay's colours: a person for BY
(say who made it), two arrows in a ring for SA (share alike), a coin with a
line through it for NC, an equals sign for ND (no changes), a zero for CC0, a
© for all rights reserved and a © with a line through it for public domain.
"""
from html import escape

from ovos_teacher_core import board as core

from . import law

WIDTH, HEIGHT, STRIP = 960, 600, 150
COLOURS = {"by": "#22a7f0", "sa": "#4cd28a", "nc": "#f5c518", "nd": "#ef5b5b", "cc0": "#c7d0dc",
           "copy": "#ffb347", "pd": "#c7d0dc"}
FONT = 'font-family="DejaVu Sans, Arial, sans-serif"'


def marks_of(drawing: dict) -> list:
    """The marks to draw for a problem's drawing: a licence's, or the marks asked about."""
    if not drawing:
        return []
    if drawing.get("marks"):
        return list(drawing["marks"])
    lic = drawing.get("license")
    if lic == "all_rights":
        return ["copy"]
    if lic == "public_domain":
        return ["pd"]
    if lic == "cc0":
        return ["cc0"]
    if lic in law.LICENSES:
        return lic.split("_")
    return []


def icon(mark: str, cx: float, cy: float, r: float = 44) -> str:
    c = COLOURS.get(mark, "#fff")
    ring = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{core.BACKGROUND}" stroke="{c}" stroke-width="6"/>'
    s = f'stroke="{c}" stroke-width="7" fill="none" stroke-linecap="round" stroke-linejoin="round"'
    if mark == "by":          # a person
        inner = (f'<circle cx="{cx}" cy="{cy - 15}" r="11" fill="{c}"/>'
                 f'<path d="M{cx - 18} {cy + 26} Q{cx - 18} {cy + 2} {cx} {cy + 2} Q{cx + 18} {cy + 2} {cx + 18} {cy + 26}" {s}/>')
    elif mark == "sa":        # two arrows going round
        inner = (f'<path d="M{cx - 22} {cy - 4} A22 22 0 0 1 {cx + 18} {cy - 12}" {s}/>'
                 f'<path d="M{cx + 18} {cy - 12} l-2 -13 M{cx + 18} {cy - 12} l-13 2" {s}/>'
                 f'<path d="M{cx + 22} {cy + 4} A22 22 0 0 1 {cx - 18} {cy + 12}" {s}/>'
                 f'<path d="M{cx - 18} {cy + 12} l2 13 M{cx - 18} {cy + 12} l13 -2" {s}/>')
    elif mark == "nc":        # a coin, crossed out
        inner = (f'<circle cx="{cx}" cy="{cy}" r="20" {s}/>'
                 f'<path d="M{cx} {cy - 10} v20" {s}/>'
                 f'<path d="M{cx - 28} {cy + 28} L{cx + 28} {cy - 28}" {s}/>')
    elif mark == "nd":        # equals: unchanged
        inner = f'<path d="M{cx - 20} {cy - 9} h40 M{cx - 20} {cy + 9} h40" {s}/>'
    elif mark == "cc0":       # zero
        inner = f'<ellipse cx="{cx}" cy="{cy}" rx="14" ry="22" {s}/>'
    else:                     # © – with a line through it when the copyright has run out
        inner = (f'<text x="{cx}" y="{cy + 17}" {FONT} font-size="50" font-weight="bold" fill="{c}" '
                 f'text-anchor="middle">©</text>')
        if mark == "pd":
            inner += f'<path d="M{cx - 30} {cy + 30} L{cx + 30} {cy - 30}" {s}/>'
    return ring + inner


LABELS = {"by": "BY", "sa": "SA", "nc": "NC", "nd": "ND", "cc0": "CC0", "copy": "©", "pd": "PD"}


def badges(marks: list) -> str:
    """A row of badges with their letters, centred in the strip under the board."""
    if not marks:
        return ""
    step = 150
    x0 = WIDTH / 2 - step * (len(marks) - 1) / 2
    cy = HEIGHT - STRIP + 56
    out = []
    for i, mark in enumerate(marks):
        cx = x0 + i * step
        out.append(icon(mark, cx, cy))
        out.append(f'<text x="{cx}" y="{cy + 80}" {FONT} font-size="26" font-weight="bold" '
                   f'fill="{core.DIM}" text-anchor="middle">{escape(LABELS.get(mark, mark.upper()))}</text>')
    return "".join(out)


def svg(b: dict) -> str:
    """teacher-core's board, with the licence's badges under it when the
    problem has one."""
    marks = marks_of((b or {}).get("drawing") or {})
    if not marks:
        return core.svg(b, WIDTH, HEIGHT)
    top = core.svg(b, WIDTH, HEIGHT - STRIP)
    # the same board on a taller page, the badges in the strip below it
    top = top.replace(f'viewBox="0 0 {WIDTH} {HEIGHT - STRIP}">', f'viewBox="0 0 {WIDTH} {HEIGHT}">', 1)
    top = top.replace(f'<rect width="{WIDTH}" height="{HEIGHT - STRIP}" fill="{core.BACKGROUND}"/>',
                      f'<rect width="{WIDTH}" height="{HEIGHT}" fill="{core.BACKGROUND}"/>', 1)
    return top.replace("</svg>", badges(marks) + "</svg>")
