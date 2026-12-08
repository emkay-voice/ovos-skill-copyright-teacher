"""The board: teacher-core's lines, with a picture under them in a strip –
our own drawings in Emkay's colours, no photos and no people's faces:

* the licence as badges, one per mark: a person for BY (say who made it),
  two arrows going round for SA, a coin crossed out for NC, an equals sign
  for ND (no changes), a zero for CC0, a © for all rights reserved and a ©
  crossed out for public domain – with the work (picture, drawing, photo,
  song, story) beside them
* "who made it": a child and the work, an arrow between them
* borrowing, copying, sharing: a book going back and forth, two sheets, one
  sheet to many
* how long: a ruler from the year the author died – +50, +60, +70, +100 –
  with this country's term lit up and this year marked (once the working has
  begun, so it doesn't give the answer away)

* what came first: two cards on a time line – the years show once the
  working has begun
* the four freedoms as four doors, 0 to 3
* software licences as chips, with a padlock for a closed program, and
  compatibility as an arrow from a component to a project
* the licence inspector: a bar for each family of licences

Everything drawn here knows no language: marks, years, licence names and
symbols only.
"""
from html import escape

from ovos_teacher_core import board as core

from . import law

WIDTH, HEIGHT, STRIP = 960, 600, 150
WHITE, DIM, ACCENT, AMBER, BG = "#ffffff", core.DIM, core.ACCENT, core.AMBER, core.BACKGROUND
COLOURS = {"by": "#22a7f0", "sa": "#4cd28a", "nc": "#f5c518", "nd": "#ef5b5b", "cc0": "#c7d0dc",
           "copy": "#ffb347", "pd": "#c7d0dc"}
FONT = 'font-family="DejaVu Sans, Arial, sans-serif"'
LABELS = {"by": "BY", "sa": "SA", "nc": "NC", "nd": "ND", "cc0": "CC0", "copy": "©", "pd": "PD"}


def _stroke(c, w=7):
    return f'stroke="{c}" stroke-width="{w}" fill="none" stroke-linecap="round" stroke-linejoin="round"'


def text(x, y, s, size=26, c=DIM, bold=True, anchor="middle"):
    weight = ' font-weight="bold"' if bold else ""
    return (f'<text x="{x}" y="{y}" {FONT} font-size="{size}"{weight} fill="{c}" '
            f'text-anchor="{anchor}">{escape(str(s))}</text>')


# ---- the licence -------------------------------------------------------------------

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
    c = COLOURS.get(mark, WHITE)
    ring = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{BG}" stroke="{c}" stroke-width="6"/>'
    s = _stroke(c)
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
    else:                     # © – crossed out when the copyright has run out
        inner = text(cx, cy + 17, "©", 50, c)
        if mark == "pd":
            inner += f'<path d="M{cx - 30} {cy + 30} L{cx + 30} {cy - 30}" {s}/>'
    return ring + inner


def work_icon(work: str, cx: float, cy: float, c: str = WHITE) -> str:
    """A picture, a drawing, a photo, a song or a story, about 80 px."""
    s = _stroke(c, 6)
    if work == "picture":     # a frame with a hill and a sun
        return (f'<rect x="{cx - 36}" y="{cy - 28}" width="72" height="56" rx="6" {s}/>'
                f'<path d="M{cx - 30} {cy + 22} L{cx - 8} {cy - 4} L{cx + 8} {cy + 10} L{cx + 18} {cy} L{cx + 30} {cy + 22}" {s}/>'
                f'<circle cx="{cx + 16}" cy="{cy - 12}" r="6" fill="{c}"/>')
    if work == "drawing":     # a sheet and a pencil
        return (f'<rect x="{cx - 30}" y="{cy - 36}" width="56" height="72" rx="4" {s}/>'
                f'<path d="M{cx - 18} {cy + 10} q10 -24 20 -6 t18 -4" {s}/>'
                f'<path d="M{cx + 14} {cy + 34} L{cx + 40} {cy + 4}" stroke="{AMBER}" stroke-width="10" stroke-linecap="round"/>')
    if work == "photo":       # a camera
        return (f'<rect x="{cx - 38}" y="{cy - 20}" width="76" height="50" rx="8" {s}/>'
                f'<path d="M{cx - 14} {cy - 20} l6 -12 h16 l6 12" {s}/>'
                f'<circle cx="{cx}" cy="{cy + 5}" r="14" {s}/>')
    if work == "song":        # two notes
        return (f'<path d="M{cx - 14} {cy + 22} V{cy - 26} L{cx + 24} {cy - 34} V{cy + 14}" {s}/>'
                f'<ellipse cx="{cx - 22}" cy="{cy + 24}" rx="10" ry="8" fill="{c}"/>'
                f'<ellipse cx="{cx + 16}" cy="{cy + 16}" rx="10" ry="8" fill="{c}"/>')
    # a story: an open book
    return (f'<path d="M{cx} {cy - 22} C{cx - 14} {cy - 32} {cx - 30} {cy - 32} {cx - 40} {cy - 26} V{cy + 26} '
            f'C{cx - 30} {cy + 20} {cx - 14} {cy + 20} {cx} {cy + 28} C{cx + 14} {cy + 20} {cx + 30} {cy + 20} {cx + 40} {cy + 26} '
            f'V{cy - 26} C{cx + 30} {cy - 32} {cx + 14} {cy - 32} {cx} {cy - 22} Z M{cx} {cy - 22} V{cy + 28}" {s}/>')


def badges(marks: list, work: str = "") -> str:
    """A row of badges with their letters – and the work in front of them."""
    if not marks:
        return ""
    step = 150
    items = len(marks) + (1 if work else 0)
    x0 = WIDTH / 2 - step * (items - 1) / 2
    cy = HEIGHT - STRIP + 56
    out = []
    if work:
        out.append(work_icon(work, x0, cy))
        out.append(f'<path d="M{x0 + 52} {cy} h36" {_stroke(DIM, 5)}/>')
        x0 += step
    for i, mark in enumerate(marks):
        cx = x0 + i * step
        out.append(icon(mark, cx, cy))
        out.append(text(cx, cy + 80, LABELS.get(mark, mark.upper())))
    return "".join(out)


# ---- level 1 ------------------------------------------------------------------------

def person(cx, cy, c=ACCENT):
    """A child, drawn simply: a head and a body – no face."""
    return (f'<circle cx="{cx}" cy="{cy - 30}" r="16" fill="{c}"/>'
            f'<path d="M{cx - 26} {cy + 36} Q{cx - 26} {cy - 8} {cx} {cy - 8} Q{cx + 26} {cy - 8} {cx + 26} {cy + 36}" '
            f'{_stroke(c, 8)}/>')


def maker(work: str) -> str:
    """Who made it: a child – an arrow – the work."""
    cy = HEIGHT - STRIP + 70
    return (person(WIDTH / 2 - 120, cy) +
            f'<path d="M{WIDTH / 2 - 70} {cy} h90 m-16 -12 l16 12 l-16 12" {_stroke(DIM, 6)}/>' +
            work_icon(work or "drawing", WIDTH / 2 + 90, cy - 4))


def borrow_copy_share() -> str:
    """A book that goes back, two sheets alike, one drawing to three people."""
    cy = HEIGHT - STRIP + 70
    xs = [WIDTH / 2 - 220, WIDTH / 2, WIDTH / 2 + 220]
    book = (work_icon("story", xs[0], cy - 6) +
            f'<path d="M{xs[0] - 50} {cy + 40} q50 22 100 0 m0 0 l-14 -4 m14 4 l-8 12" {_stroke(ACCENT, 5)}/>')
    two = (f'<rect x="{xs[1] - 40}" y="{cy - 40}" width="50" height="64" rx="4" {_stroke(WHITE, 6)}/>'
           f'<rect x="{xs[1] - 14}" y="{cy - 22}" width="50" height="64" rx="4" fill="{BG}" stroke="{AMBER}" stroke-width="6"/>')
    share = (work_icon("drawing", xs[2] - 30, cy) +
             "".join(f'<path d="M{xs[2] + 8} {cy} L{xs[2] + 38} {cy + dy}" {_stroke(COLOURS["sa"], 4)}/>'
                     f'<circle cx="{xs[2] + 50}" cy="{cy + dy}" r="9" fill="{COLOURS["sa"]}"/>' for dy in (-30, 0, 30)))
    return book + two + share


# ---- how long ---------------------------------------------------------------------------

def term_ruler(drawing: dict) -> str:
    """From the year the author died: +50, +60, +70, +100, this country's term
    lit up, and this year as a line."""
    died, term, year = drawing.get("died"), drawing.get("term"), drawing.get("year")
    if died is None or year is None:
        return ""
    y = HEIGHT - STRIP + 60
    x0, x1, span = 90, WIDTH - 90, 110

    def at(n):
        return x0 + (x1 - x0) * n / span
    out = [f'<path d="M{x0} {y} H{x1}" {_stroke(DIM, 5)}/>', text(x0, y + 46, f"† {died}", 26, WHITE)]
    for n in (50, 60, 70, 100):
        lit = n == term
        c = ACCENT if lit else DIM
        out.append(f'<path d="M{at(n)} {y - 14} v28" {_stroke(c, 7 if lit else 4)}/>')
        out.append(text(at(n), y + 46, f"+{n}", 28 if lit else 22, c))
    since = year - died
    if 0 <= since <= span:
        out.append(f'<path d="M{at(since)} {y - 40} v40" {_stroke(AMBER, 6)}/>')
        out.append(text(at(since), y - 48, year, 24, AMBER))
    return "".join(out)


# ---- level 3 and 4 ------------------------------------------------------------------------

def timeline(events: list, show_years: bool) -> str:
    y = HEIGHT - STRIP + 60
    out = [f'<path d="M120 {y} H{WIDTH - 120}" {_stroke(DIM, 5)}/>']
    if show_years:
        events = sorted(events, key=lambda e: law.HISTORY[e]["year"])
    for i, e in enumerate(events):
        cx = WIDTH / 2 + (i - (len(events) - 1) / 2) * 340
        out.append(f'<rect x="{cx - 130}" y="{y - 34}" width="260" height="56" rx="14" fill="{BG}" '
                   f'stroke="{ACCENT}" stroke-width="5"/>')
        out.append(text(cx, y + 6, law.HISTORY[e]["written"], 28, WHITE))
        if show_years:
            out.append(text(cx, y + 62, law.HISTORY[e]["year"], 26, AMBER))
    return "".join(out)


def doors() -> str:
    """The four freedoms as four doors, numbered 0 to 3."""
    y = HEIGHT - STRIP + 20
    colours = [COLOURS["by"], COLOURS["sa"], COLOURS["nc"], COLOURS["nd"]]
    out = []
    for i, c in enumerate(colours):
        x = WIDTH / 2 + (i - 1.5) * 150 - 40
        out.append(f'<path d="M{x} {y + 110} V{y + 20} Q{x} {y} {x + 40} {y} Q{x + 80} {y} {x + 80} {y + 20} V{y + 110}" '
                   f'fill="{BG}" stroke="{c}" stroke-width="6"/>')
        out.append(f'<circle cx="{x + 68}" cy="{y + 80}" r="5" fill="{c}"/>')
        out.append(text(x + 40, y + 70, i, 40, c))
    return "".join(out)


def padlock(cx, cy, c=AMBER):
    return (f'<rect x="{cx - 26}" y="{cy - 6}" width="52" height="42" rx="6" fill="{c}"/>'
            f'<path d="M{cx - 16} {cy - 6} V{cy - 20} a16 16 0 0 1 32 0 V{cy - 6}" {_stroke(c, 7)}/>')


def chip(cx, cy, label, c=ACCENT):
    w = max(150, 22 * len(label))
    return (f'<rect x="{cx - w / 2}" y="{cy - 30}" width="{w}" height="56" rx="28" fill="{BG}" '
            f'stroke="{c}" stroke-width="5"/>' + text(cx, cy + 9, label, 28, WHITE))


def software(d: dict) -> str:
    """Licence chips; a padlock for a closed program; an arrow from a
    component to a project for compatibility."""
    cy = HEIGHT - STRIP + 66
    lics = d.get("licenses") or []
    if d.get("project"):
        project = d["project"]
        label = law.SOFTWARE[project]["written"] if project in law.SOFTWARE else ""
        out = chip(WIDTH / 2 - 220, cy, law.SOFTWARE[lics[0]]["written"])
        out += f'<path d="M{WIDTH / 2 - 100} {cy} h170 m-18 -14 l18 14 l-18 14" {_stroke(DIM, 6)}/>'
        if project == "closed":
            out += padlock(WIDTH / 2 + 220, cy - 8)
        else:
            out += chip(WIDTH / 2 + 220, cy, label, AMBER)
        return out
    out = "".join(chip(WIDTH / 2 + (i - (len(lics) - 1) / 2) * 260 - (60 if d.get("closed") else 0), cy,
                       law.SOFTWARE[lic]["written"]) for i, lic in enumerate(lics))
    if d.get("closed"):
        out += f'<path d="M{WIDTH / 2 + 50} {cy} h70" {_stroke(DIM, 6)}/>' + padlock(WIDTH / 2 + 170, cy - 8)
    return out


TALLY_COLOURS = {"apache": "#22a7f0", "mit": "#4cd28a", "bsd": "#7CB342", "isc": "#40DBB0", "psf": "#3A86C8",
                 "lgpl": "#f5c518", "mpl": "#ffb347", "gpl": "#ef5b5b", "agpl": "#C2185B", "cc0": "#c7d0dc",
                 "other": "#555", "unknown": "#333"}
TALLY_LABELS = {"apache": "Apache", "mit": "MIT", "bsd": "BSD", "isc": "ISC", "psf": "PSF", "lgpl": "LGPL",
                "mpl": "MPL", "gpl": "GPL", "agpl": "AGPL", "cc0": "CC0", "other": "…", "unknown": "?"}


def tally_svg(counts: dict) -> str:
    """The licence inspector: a bar for each family, the biggest first."""
    rows = sorted(counts.items(), key=lambda kv: -kv[1])[:9]
    total = sum(counts.values()) or 1
    top = max([n for _, n in rows] or [1])
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}">',
           f'<rect width="{WIDTH}" height="{HEIGHT}" fill="{BG}"/>',
           text(WIDTH / 2, 70, total, 56, WHITE)]
    for i, (fam, n) in enumerate(rows):
        y = 120 + i * 52
        w = (WIDTH - 340) * n / top
        out.append(text(150, y + 30, TALLY_LABELS.get(fam, fam), 28, WHITE, anchor="end"))
        out.append(f'<rect x="170" y="{y}" width="{max(w, 4)}" height="38" rx="8" fill="{TALLY_COLOURS.get(fam, DIM)}"/>')
        out.append(text(180 + w, y + 29, n, 26, DIM, anchor="start"))
    out.append("</svg>")
    return "".join(out)


# ---- the board ---------------------------------------------------------------------------

def picture(b: dict) -> str:
    """What goes in the strip under the board for this problem, or ""."""
    d = (b or {}).get("drawing") or {}
    scene = d.get("scene")
    if scene == "maker":
        return maker(d.get("work"))
    if scene == "bcs":
        return borrow_copy_share()
    step = b.get("step")
    begun = step is not None and step >= 0
    if scene == "term":
        return term_ruler(d) if begun else ""
    if scene == "timeline":
        return timeline(d.get("events") or [], begun)
    if scene == "doors":
        return doors()
    if scene == "software":
        return software(d)
    return badges(marks_of(d), d.get("work", ""))


def svg(b: dict) -> str:
    """teacher-core's board, with our picture in a strip under it when the
    problem has one."""
    extra = picture(b)
    if not extra:
        return core.svg(b, WIDTH, HEIGHT)
    top = core.svg(b, WIDTH, HEIGHT - STRIP)
    # the same board on a taller page, the picture in the strip below it
    top = top.replace(f'viewBox="0 0 {WIDTH} {HEIGHT - STRIP}">', f'viewBox="0 0 {WIDTH} {HEIGHT}">', 1)
    top = top.replace(f'<rect width="{WIDTH}" height="{HEIGHT - STRIP}" fill="{BG}"/>',
                      f'<rect width="{WIDTH}" height="{HEIGHT}" fill="{BG}"/>', 1)
    return top.replace("</svg>", extra + "</svg>")
