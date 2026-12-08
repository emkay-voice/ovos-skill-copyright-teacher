"""Writes the texts for the languages Emkay ships besides English and Danish
(those are in locale/ by hand) from tools/translations/<lang>.py, so they can
be reviewed and corrected in one place. Machine translated and only loosely
read through – corrections from native speakers are welcome. Run from the
repository root:

    python tools/translations.py

Each language file has:
  T          {file in locale/ without ".dialog" (".voc"/".intent" kept): text, or a list of lines}
             "step_where_law_*" / "place_*"-style keys ending in "_*" are written for eu, eea and country
  COUNTRIES  {country code: the country with its preposition – "in Dänemark", "aux États-Unis"}
             (the place dialogs put it in as it is, so each language can say it its own way)
  SKILL      {"name", "description", "examples"} -> skill.json
  PANEL      {"copyright.title", "copyright.intro"} -> controlpanel.json, with teacher-core's shared words

The written forms for the board (write_*.dialog) are made from the texts, as
for English: spelled-out marks like "B Y N C" become "BY-NC". It checks that
every language has every file English has, with the same {fields}.
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCALE = ROOT / "locale"
FIELDS = re.compile(r"{(\w+)}")
WHERE = ("eu", "eea", "country")
ZERO = "nul|zero|null|cero|zéro|noll|zerro|huts|hutsa"
COMPACT = [(rf"C C ({ZERO})", "CC0"), ("B Y N C N D", "BY-NC-ND"), ("B Y N C S A", "BY-NC-SA"), ("B Y S A", "BY-SA"),
           ("B Y N C", "BY-NC"), ("B Y N D", "BY-ND"), ("B Y", "BY"), ("S A", "SA"), ("N C", "NC"), ("N D", "ND"),
           ("L G P L", "LGPL"), ("A G P L", "AGPL"), ("G P L", "GPL"), ("M I T", "MIT"), ("B S D", "BSD"),
           ("M P L", "MPL"), ("S P D X", "SPDX"), ("C L A", "CLA"), ("D C O", "DCO")]
SKIP = ("skill.json", "controlpanel.json", "countries.value")


def compact(text):
    for a, b in COMPACT:
        text = re.sub(rf"(?<![^\W\d_]){a}(?![^\W\d_])", b, text)
    return text


def load(lang):
    spec = importlib.util.spec_from_file_location(lang, ROOT / "tools" / "translations" / f"{lang}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def core_panel(lang):
    """teacher-core's shared control-panel words, in this language."""
    import ovos_teacher_core
    path = Path(ovos_teacher_core.__file__).parent / "locale" / lang / "controlpanel.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def fields(lines):
    return {f.lower() for line in lines for f in FIELDS.findall(line)}


def english():
    """{file name: lines} for every English file the languages need."""
    out = {}
    for path in sorted((LOCALE / "en-US").iterdir()):
        if path.name in SKIP or path.name.startswith("write_"):
            continue
        out[path.name] = [x for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]
    return out


def texts(mod):
    out = {}
    for key, value in mod.T.items():
        lines = [value] if isinstance(value, str) else list(value)
        keys = [key[:-1] + w for w in WHERE] if key.endswith("_*") else [key]
        for k in keys:
            out[k if k.endswith((".voc", ".intent")) else k + ".dialog"] = lines
    return out


def write_language(lang, en):
    mod = load(lang)
    t = texts(mod)
    problems = [f"{lang}: {name} is missing" for name in en if name not in t]
    problems += [f"{lang}: {name} is not an English file" for name in t if name not in en]
    for name, lines in t.items():
        if name in en and name.endswith((".dialog", ".intent")) and fields(lines) != fields(en[name]):
            problems.append(f"{lang}: {name} has {sorted(fields(lines))}, English {sorted(fields(en[name]))}")
    if problems:
        return problems
    d = LOCALE / lang
    d.mkdir(exist_ok=True)
    for old in d.iterdir():
        if old.name != "controlpanel.json":
            old.unlink()
    for name, lines in t.items():
        (d / name).write_text("\n".join(lines) + "\n", encoding="utf-8")
    for written in (LOCALE / "en-US").glob("write_*"):
        lines = t[written.name[len("write_"):]]
        (d / written.name).write_text("\n".join(compact(x) for x in lines) + "\n", encoding="utf-8")
    (d / "countries.value").write_text("".join(f"{k},{v}\n" for k, v in sorted(mod.COUNTRIES.items())),
                                       encoding="utf-8")
    skill = json.loads((LOCALE / "en-US" / "skill.json").read_text(encoding="utf-8"))
    skill.update(mod.SKILL)
    (d / "skill.json").write_text(json.dumps(skill, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    panel = {**core_panel(lang), **mod.PANEL}
    (d / "controlpanel.json").write_text(json.dumps(panel, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return []


if __name__ == "__main__":
    en = english()
    langs = sys.argv[1:] or sorted(p.stem for p in (ROOT / "tools" / "translations").glob("*.py"))
    problems = [p for lang in langs for p in write_language(lang, en)]
    print("\n".join(problems) or f"wrote {', '.join(langs)}")
    sys.exit(1 if problems else 0)
