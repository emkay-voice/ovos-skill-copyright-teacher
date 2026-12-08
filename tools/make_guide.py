"""Write the teacher's guide – docs/guide/ – from the teacher itself.

    python tools/make_guide.py            # the Markdown and the boards
    python tools/make_guide.py --pdf      # and the PDF (needs weasyprint and markdown)

A whole lesson as it goes, every topic on its own page (levels, examples
with the answer and the "why", a lesson with the boards as Emkay shows them,
the mistakes it recognises), the curriculum map, the questions it answers,
the sources of every rule and a worksheet per level are taken from the code,
the tables in law/ and the English texts, so the guide says what the teacher
really does. The chapters told in words – the introduction, how it teaches,
lesson plans, accuracy, privacy and languages – are the hand-written files in
docs/guide/ (00-, 01-, 03-, 20-); this script leaves those alone and writes
the rest.

The examples are for a teacher in Denmark (the country comes from the
assistant's location); the guide says so.

It needs the skill and ovos-teacher-core installed (pip install -e ".[test]").
"""
import argparse
import os
import re
import shutil
import tempfile
from os.path import dirname, join

from ovos_teacher_core import curriculum as cur
from ovos_teacher_core.engine import BOTH, SCREEN, VOICE
from ovos_teacher_core.lesson import Lesson
from ovos_utils.fakebus import FakeBus

from ovos_skill_copyright_teacher import CopyrightTeacherSkill, board, law

ROOT = dirname(dirname(os.path.abspath(__file__)))
GUIDE = join(ROOT, "docs", "guide")
PICS = join(GUIDE, "boards")
LANG, COUNTRY = "en-US", "dk"
FIT = {VOICE: "by voice alone", BOTH: "by voice, better with the screen", SCREEN: "needs the screen"}
LEVELS = [("Level 1 – who owns a drawing? (ages 6–9)", ["mine", "borrow_copy_share"]),
          ("Level 2 – may I use it? (ages 10–13)", ["copyright_basics", "how_long", "cc_marks", "may_i",
                                                   "free_or_gratis"]),
          ("Level 3 – free software and open source (ages 14–18)", ["four_freedoms", "copyleft", "history",
                                                                    "where_in_world", "world", "ip_kind"]),
          ("Level 4 – practice (adults and developers)", ["compatibility", "practice", "data_models"])]

CopyrightTeacherSkill.lang = property(lambda self: LANG)
CopyrightTeacherSkill.country = lambda self: COUNTRY
CopyrightTeacherSkill.__del__ = lambda self: None
SKILL = CopyrightTeacherSkill(bus=FakeBus(), skill_id="guide.copyright")
SKILL.settings["learners_file"] = join(tempfile.mkdtemp(), "learners.json")
SKILL.initialize()
BY_ID = SKILL.engines
MAP = cur.load(join(ROOT, "curriculum"), list(BY_ID.values()))


def teacher(seed=3):
    import random
    t = SKILL._teacher()
    t.renderer.rng = random.Random(seed)
    return t


R = teacher().renderer


def line(key, data=None):
    try:
        return R.line(key, data or {})
    except KeyError:
        return None


def write(path, text):
    os.makedirs(dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text.rstrip() + "\n")


def board_svg(b, name, up=""):
    os.makedirs(PICS, exist_ok=True)
    with open(join(PICS, f"{name}.svg"), "w", encoding="utf-8") as f:
        f.write(board.svg(b))
    return f"{up}boards/{name}.svg"


def said_answer(value):
    """How a learner would say an answer: the choice's name."""
    return R.say(value, "answer")


def run_lesson(eid, level, name, count, wrong_at, teacher_tag, child_tag):
    """A lesson as it goes – shown, done together, then alone, wrong the
    typical way once (at answer ``wrong_at``) – as lines, and its boards."""
    t = teacher()
    t.practice_count = count
    learner = t.progress.add(name, BY_ID[eid].level(level).grade)
    session = Lesson(t, learner, eid, level=level, mode="lesson", count=count, seed=11)
    turn, asked, out, boards = session.start(), 0, [], []
    while True:
        for said, b in zip(turn.lines, turn.boards or [None] * len(turn.lines)):
            out.append(f"{teacher_tag} {said}  ")
            if b and b.get("drawing") and (not boards or b["title"] == boards[0]["title"]):
                boards.append(b)
        if turn.done or not turn.expect:
            break
        p, asked = session.last_problem, asked + 1
        value = next(iter(p.mistakes)) if asked == wrong_at and p.mistakes else p.answer
        heard = said_answer(value)
        out.append(f"{child_tag} {cap(heard)}  ")
        turn = session.respond(heard)
    return out, boards


def picks_of(boards):
    shown = [b for b in boards if b.get("step", -1) >= 0]
    return ([boards[0]] + [shown[i] for i in sorted({len(shown) // 2, len(shown) - 1})][-2:]) if shown \
        else boards[:1]


def lesson(eid, level):
    """A topic's lesson, short – and up to three of its boards."""
    out, boards = run_lesson(eid, level, "Ida", 2, 2, "> **Emkay:**", "> *Learner:*")
    return out, [board_svg(b, f"{eid}-{level}-{n}", "../") for n, b in enumerate(picks_of(boards))]


def why(p):
    """What the teacher explains after a problem – without the line on where it holds."""
    return " ".join(filter(None, (line("step_" + s.key, s.data) for s in p.steps
                                  if not s.key.startswith("where_"))))


def problems(e, level=None, n=4, start=0):
    """Generated problems of an engine – different questions with different
    explanations – at ``level`` (or every level in turn)."""
    seen, out = set(), []
    levels = [level] if level else [lv.id for lv in e.levels]
    for seed in range(start, start + 200):
        lvl = levels[seed % len(levels)]
        p = e.generate(lvl, seed)
        q = line("q_" + p.question, p.data)
        if not q or q in seen or why(p) in seen:
            continue
        seen |= {q, why(p)}
        out.append((q, p))
        if len(out) == n:
            break
    return out


def _expand(pattern):
    """Every sentence of an intent line: "let's (practise|practice) (a|b)" → four."""
    m = re.search(r"\(([^()]*)\)", pattern)
    if not m:
        return [re.sub(r"\s+", " ", pattern).strip()]
    return [s for alt in m.group(1).split("|") for s in _expand(pattern[:m.start()] + alt + pattern[m.end():])]


def _sentences():
    with open(join(ROOT, "locale", LANG, "lesson.intent"), encoding="utf-8") as f:
        return [s for ln in f if ln.strip() and not ln.startswith("#") for s in _expand(ln.strip())]


SENTENCES = _sentences()


def phrase(eid):
    """What a learner says to start a lesson in the topic – the first sentence
    of lesson.intent that picks it."""
    found = [s for s in SENTENCES if SKILL.topic_in(s) == eid]
    return next((s for s in found if s.startswith("let's practise")), found[0] if found else None)


def grades(e):
    g0, g1 = line("grade_" + e.grade_from), line("grade_" + e.grade_to)
    return g0 if g0 == g1 else f"{g0} to {g1}"


def mistakes_of(e):
    found = {}
    for lvl in e.levels:
        for seed in range(40):
            p = e.generate(lvl.id, seed)
            for given, key in p.mistakes.items():
                if key not in found:
                    text = line(f"mistake_{key}", {**p.data, "given": given, "answer": p.answer})
                    if text:
                        found[key] = text
    return found


def doc_of(e):
    """The engine's own description – or its module's first paragraph."""
    doc = type(e).__doc__ or (__import__(type(e).__module__, fromlist=["x"]).__doc__ or "").split("\n\n")[0]
    return re.sub(r"\s+", " ", doc.strip()).replace("``", "`")


def cap(s):
    return s[:1].upper() + s[1:]


def level_no(eid):
    return next(n for n, (_, eids) in enumerate(LEVELS, 1) if eid in eids)


def topic_page(e, n):
    start = phrase(e.id)
    say = f" · say \"{start}\"" if start else ""
    out = [f"# {n}. {cap(line(f'topic_{e.id}'))}", "",
           f"*Level {level_no(e.id)} · {grades(e)} · {FIT[e.voice_fit]}{say}*", ""]
    if line(f"intro_{e.id}"):
        out += [f"> {line(f'intro_{e.id}')}", ""]
    out += [doc_of(e), "", "| Level | Grade | Settings |", "|---|---|---|"]
    for lvl in e.levels:
        knobs = "; ".join(f"{k.replace('_', ' ')}: {', '.join(map(str, v)) if isinstance(v, list) else v}"
                          for k, v in lvl.params.items()) or "–"
        out.append(f"| {lvl.id.replace('_', ' ')} | {line('grade_' + lvl.grade)} | {knobs} |")
    out += ["", "## Examples", "", "Generated by the teacher, as it says them – the question, the right answer "
            "and what the teacher explains then:", ""]
    for q, p in problems(e, n=5):
        out += [f"> **Teacher:** {q}  ", f"> **Right answer:** {cap(said_answer(p.answer))}  ",
                f"> **Then:** {why(p)}", ""]
    if line(f"hint_{e.id}"):
        out += [f"**Hint, when asked:** {line(f'hint_{e.id}')}", ""]
    said, pics = lesson(e.id, e.levels[min(1, len(e.levels) - 1)].id)
    out += ["## A lesson, as it goes", "", "The learner's second answer is wrong on purpose:", "", *said, ""]
    if pics:
        out += ["**On the screen:**", "", " ".join(f"![]({p})" for p in pics), ""]
    mistakes = mistakes_of(e)
    if mistakes:
        out += ["## Mistakes it recognises", ""] + [f"- *{k.replace('_', ' ')}* – \"{v}\"" for k, v in
                                                   mistakes.items()] + [""]
    return "\n".join(out)


def topic_files():
    """[(engine id, file name, number)] in the order of the levels."""
    order = [eid for _, eids in LEVELS for eid in eids]
    return [(eid, f"{n:02d}-{eid.replace('_', '-')}.md", n) for n, eid in enumerate(order, 1)]


def topics_page(files):
    out = ["# The topics", "", "Every topic, level by level. Each has its own page with what the teacher says to "
           "start, examples with the right answer and what the teacher explains, a lesson as it goes with the "
           "boards, and the mistakes it recognises – the material for a lesson or a worksheet.", "",
           "The examples are for an assistant whose location is Denmark: every answer says where it holds, and "
           "that comes from the assistant's own location.", ""]
    for title, eids in LEVELS:
        out += [f"## {title}", "", "| | Topic | Works | Grades |", "|---|---|---|---|"]
        for eid, fname, n in files:
            if eid in eids:
                e = BY_ID[eid]
                out.append(f"| {n} | [{cap(line('topic_' + eid))}](topics/{fname}) | {FIT[e.voice_fit]} | "
                           f"{grades(e)} |")
        out.append("")
    return "\n".join(out)


def transcript_page():
    """A whole lesson in "May I?", as it really goes, with one wrong answer."""
    eid, level = "may_i", "nc"
    said, boards = run_lesson(eid, level, "Sofie", 3, 3, "**Teacher:**", "**Child:**")
    pics = [board_svg(b, f"transcript-{n}") for n, b in enumerate(picks_of(boards))]
    out = ["# A lesson, as it really goes", "",
           f"A child in {line('grade_' + BY_ID[eid].level(level).grade)} doing *{line('topic_' + eid)}*, on an "
           "assistant whose location is Denmark: first the teacher shows one, then they do one together, then "
           "the child practises. The child gets one wrong on purpose here, to show what the teacher does then. "
           "Nothing in this transcript is written by hand: it is the teacher's own output.", "", *said, ""]
    if pics:
        out += ["What the screen shows along the way:", "", " ".join(f"![]({p})" for p in pics), ""]
    return "\n".join(out)


def worksheets_page():
    """One worksheet per level, from the teacher's own questions, with the key at the end."""
    out = ["# Worksheets", "", "One sheet per level, made from the teacher's own questions. Tick an answer and "
           "write why – the why is the lesson. The answers, with what the teacher explains, are at the end of "
           "the chapter. Good after a lesson with Emkay, or as the start of a talk in class. The answers are for "
           "an assistant in Denmark – mostly they hold everywhere, but the time it takes for a book to become "
           "free does not.", ""]
    keys = []
    for (title, eids), level in zip(LEVELS, range(1, 5)):
        out += [f"## {title}", "", "*Name: ______________________*", ""]
        rows, n = [], 0
        for eid in eids:
            e = BY_ID[eid]
            per = 4 if len(eids) <= 3 else 3 if len(eids) <= 5 else 2
            for q, p in problems(e, n=per, start=100):
                n += 1
                boxes = " ".join(f"☐ {cap(said_answer(c))}" for c in p.choices)
                out.append(f"{n}. {q}  \n   {boxes}  \n   Why? ________________________________________")
                rows.append((n, cap(said_answer(p.answer)), why(p)))
        out.append("")
        keys.append((title, rows))
    out += ["## The answers", ""]
    for title, rows in keys:
        out += [f"### {title}", ""] + [f"{n}. **{a}** – {w}" for n, a, w in rows] + [""]
    return "\n".join(out)


def map_page():
    out = ["# The curriculum map", "", "Our own reading of what children and young people can learn about "
           "copyright, licences and free software, grade by grade, on teacher-core's one ladder for all "
           "countries. *Practical* goals are things to do away from the questions. Level 4 – practice for "
           "adults and developers – sits at the top of the ladder.", ""]
    for g, goals in MAP.goals.items():
        grade = line('grade_' + g)
        out += [f"## {grade[:1].upper() + grade[1:]}", ""]
        for goal in goals:
            name = line(f"goal_{goal.id}") or goal.id
            if goal.activity:
                out.append(f"- **{name}** – {line(goal.activity)}")
            else:
                games = ", ".join(f"{line('topic_' + ref.split('/')[0])} ({ref.split('/')[1].replace('_', ' ')})"
                                  for ref in goal.practise)
                out.append(f"- **{name}** – {games}")
        out.append("")
    return "\n".join(out)


def questions_page():
    asked = ["What is copyright?", "What is public domain?", "How long does copyright last?",
             "May I use a CC BY-NC picture on t-shirts I sell?", "Can I use a CC BY-SA song in a video I put on YouTube?",
             "What is the difference between free and gratis?", "What is copyleft?", "What is the GPL?",
             "Who is Richard Stallman?", "May I use Apache 2.0 code in a GPL 2 only project?",
             "What license do you have?"]
    out = ["# Questions it answers", "", "Asked of the assistant at any time – not only in a lesson – the "
           "copyright teacher answers these before Wikipedia and the like, says where the answer holds and that "
           "it is not legal advice, and then offers to practise. Parents can switch it off in the control panel "
           "(\"Answer questions\").", ""]
    for q in asked:
        a = SKILL.answer_question(q)
        if a:
            offer = f" – then: *{line(a['offer'], a.get('offer_data'))}*" if a.get("offer") else ""
            out.append(f"- \"{q}\" → \"{a['answer']}\"{offer}")
    out += ["", "\"What are you made of?\" and \"Which licence does the skill you just used have?\" are "
            "answered by the licence inspector, from the licences of the packages installed on the assistant."]
    return "\n".join(out) + "\n"


def sources_page():
    def rows(table, cols):
        out = ["| " + " | ".join(c for c, _ in cols) + " | Source | Checked |",
               "|" + "---|" * (len(cols) + 2)]
        for key, rule in table.items():
            out.append("| " + " | ".join(str(f(key, rule)) for _, f in cols) +
                       f" | {rule['source']} | {rule['checked']} |")
        return out
    out = ["# Where the rules come from", "", "Every answer is worked out from the tables in `law/`. Each rule "
           "has a source and the date it was last checked against it; laws change, so the tables are checked "
           "again from time to time. The rules are the general ones, explained in broad strokes – never legal "
           "advice.", "", "## Licences", ""]
    out += rows(law.LICENSES, [("Licence", lambda k, r: r["written"]),
                               ("Allows", lambda k, r: ", ".join(x.replace("_", " ") for x in (
                                   "credit", "share_alike", "commercial", "changes", "permission") if r.get(x)))])
    out += ["", "*credit*: say who made it; *share alike*: your version gets the same licence; *commercial*: may "
            "earn money; *changes*: may be changed; *permission*: nothing without asking.", "",
            "## How long copyright lasts", ""]
    out += rows(law.REGIONS, [("Region", lambda k, r: k.upper()),
                              ("Years after death", lambda k, r: r["term"]),
                              ("Earlier rule", lambda k, r: f"died before {r['died_before']}: {r['old_term']} years"
                               if r.get("died_before") else ("by publication before 1978" if r.get("us") else ""))])
    countries = {}
    for c, r in law.COUNTRIES.items():
        countries.setdefault(r, []).append(c.upper())
    out += ["", "Countries: " + "; ".join(f"{r.upper()}: {', '.join(cs)}" for r, cs in countries.items()) +
            ". Any other country – or none set – gets the careful answer, from what holds nearly everywhere.",
            "", "## Software licences", ""]
    out += rows(law.SOFTWARE, [("Licence", lambda k, r: r["written"]), ("Kind", lambda k, r: r["kind"]),
                               ("In a closed program", lambda k, r: "yes" if r["closed_ok"] else "no")])
    out += ["", f"Compatibility: {law.COMPAT['source']} (checked {law.COMPAT['checked']}).", "",
            "## History", ""]
    out += rows(law.HISTORY, [("Event", lambda k, r: r["written"]), ("Year", lambda k, r: r["year"])])
    return "\n".join(out)


def chapters():
    return sorted(f for f in os.listdir(GUIDE) if re.match(r"\d\d-.*\.md$", f))


def index(files):
    titles = {}
    for f in chapters():
        with open(join(GUIDE, f), encoding="utf-8") as fh:
            titles[f] = fh.readline().lstrip("# ").strip()
    out = ["# Emkay's copyright teacher – a guide for teachers and parents", "",
           "**[Download the whole guide as a PDF](emkay-copyright-teacher-guide.pdf)** – or read it here:", ""]
    for n, f in enumerate(titles, 1):
        out.append(f"{n}. [{titles[f]}]({f})")
        if f == "10-topics.md":
            out += [f"   - [{cap(line('topic_' + eid))}](topics/{fname})" for eid, fname, _ in files]
    out += ["", "Most of this guide is made from the teacher itself by "
            "[`tools/make_guide.py`](../../tools/make_guide.py), so it says what the teacher really does. "
            "The chapters told in words are the hand-written files here."]
    return "\n".join(out)


CSS = """
@page { size: A4; margin: 18mm 16mm 20mm 16mm; }
body { font-family: "Noto Sans", "DejaVu Sans", Arial, sans-serif; font-size: 10pt; line-height: 1.5; color: #1b2430; }
h1 { font-size: 22pt; color: #0b5c8f; page-break-before: always; margin-top: 0; }
h1:first-of-type { page-break-before: avoid; }
h2 { font-size: 14pt; color: #0b5c8f; margin-top: 16pt; page-break-after: avoid; }
table { border-collapse: collapse; width: 100%; font-size: 8pt; margin: 6pt 0 12pt; }
th, td { border: 1px solid #d5dbe3; padding: 3pt 5pt; vertical-align: top; text-align: left; word-break: break-word; }
th { background: #eef3f8; }
blockquote { margin: 4pt 0; padding: 1pt 10pt; border-left: 3px solid #22a7f0; background: #f5f9fc; }
blockquote p { margin: 1pt 0; }
img { width: 32%; margin: 2pt 0.5%; border-radius: 6px; }
blockquote, tr, img { page-break-inside: avoid; }
"""


def build_pdf(files):
    import markdown
    from weasyprint import HTML
    parts = []
    for f in chapters():
        parts.append(join(GUIDE, f))
        if f == "10-topics.md":
            parts += [join(GUIDE, "topics", fname) for _, fname, _ in files]
    text = "\n\n".join(open(f, encoding="utf-8").read() for f in parts)
    text = re.sub(r"\]\((topics/)?[^)]+\.md\)", "]()", text).replace("](../boards/", "](boards/")
    html = markdown.markdown(text, extensions=["tables"])
    out = join(GUIDE, "emkay-copyright-teacher-guide.pdf")
    HTML(string=f"<html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{html}</body></html>",
         base_url=GUIDE).write_pdf(out)
    print("wrote", out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--pdf", action="store_true", help="also write the PDF")
    args = ap.parse_args()
    shutil.rmtree(PICS, ignore_errors=True)
    shutil.rmtree(join(GUIDE, "topics"), ignore_errors=True)
    files = topic_files()
    write(join(GUIDE, "02-a-lesson-transcript.md"), transcript_page())
    for eid, fname, n in files:
        write(join(GUIDE, "topics", fname), topic_page(BY_ID[eid], n))
    write(join(GUIDE, "10-topics.md"), topics_page(files))
    write(join(GUIDE, "11-curriculum-map.md"), map_page())
    write(join(GUIDE, "12-questions.md"), questions_page())
    write(join(GUIDE, "13-sources.md"), sources_page())
    write(join(GUIDE, "14-worksheets.md"), worksheets_page())
    write(join(GUIDE, "README.md"), index(files))
    print("wrote", GUIDE)
    if args.pdf:
        build_pdf(files)
    SKILL.shutdown()
