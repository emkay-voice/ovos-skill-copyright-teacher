"""Copyright Teacher: who owns what you make, and what may others do with it –
copyright, public domain, Creative Commons, and gratis vs. free.

Built on ovos-teacher-core, which does the teaching – the lesson (I show you,
we do one together, you practise), quick practice, the quiz, levels, reviews
and learners. This skill brings the subject:

* **May I?** – a work, a licence and something you want to do with it; the
  answer and the "why" are worked out from the licence table (law/).
* **Where it applies** – copyright is national law. The country comes from
  the assistant's location in mycroft.conf, the region (the EU, the EEA, the
  USA …) from the country, and every answer says where it holds. When the
  country isn't known the teacher says so and answers carefully.
* **Answers in the pipeline** – "what is public domain?", "may I use a CC
  BY-NC picture on t-shirts I sell?", "how long does copyright last?" are
  answered through OVOS' common query (teacher-core's answer_question), with
  "shall we practise it?" afterwards.

The law is explained in broad strokes, never as legal advice.
"""
import re
from os.path import dirname, join

from ovos_teacher_core.answer import Answer
from ovos_teacher_core.lesson import Lesson
from ovos_teacher_core.skill import TeacherSkill
from ovos_teacher_core.speech import Renderer, find_file, lang_dir
from ovos_utils import classproperty
from ovos_utils.process_utils import RuntimeRequirements

from . import board, inspector, law
from .engines import all_engines

#: values said by a dialog of their own: <field> -> <prefix><value>.dialog
NAMED = {"work": "name_work_", "it": "name_it_", "license": "name_license_", "meaning": "meaning_",
         "thing": "thing_", "situation": "situation_", "a": "name_event_", "b": "name_event_",
         "first": "name_event_", "later": "name_event_", "software": "name_software_",
         "freedom_case": "freedom_case_", "freedom": "name_answer_", "component": "name_software_",
         "project": "name_project_", "ip_case": "ip_case_"}
#: fields that are a place: said "in Denmark and the rest of the EU"
PLACES = ("where", "other")
#: what a choice or an answer is called: the first of these that exists
CHOICE_NAMES = ("name_mark_{}", "name_answer_{}", "name_event_{}")
MARK_WRITTEN = {"by": "BY", "sa": "SA", "nc": "NC", "nd": "ND", "cc0": "CC0"}
#: the questions about a topic the teacher answers in the pipeline, and the engine to practise after
ABOUT = {"copyright": "copyright_basics", "public_domain": "how_long", "creative_commons": "cc_marks",
         "cc0": "cc_marks", "free_gratis": "free_or_gratis", "how_long": "how_long",
         "emkay_license": "free_or_gratis", "gpl": "copyleft", "copyleft": "copyleft",
         "open_source": "history", "stallman": "history", "four_freedoms": "four_freedoms",
         "made_of": "copyleft", "agpl": "practice", "lgpl": "practice", "spdx": "practice", "cla": "practice",
         "dco": "practice"}
#: a confident answer: the teacher really knows these
CONF_MAY_I, CONF_ABOUT = 0.9, 0.85


def _norm(text: str) -> str:
    """Lower case, no punctuation, marks run together ("CC BY-NC" -> "cc by nc")."""
    text = (text or "").lower().replace("-", " ").replace("‐", " ")
    text = re.sub(r"[^\w\s]", " ", text)
    return f" {' '.join(text.split())} "


class CopyrightTeacherSkill(TeacherSkill):
    teacher_id = "copyright"

    @classproperty
    def runtime_requirements(self):
        # everything happens on the device: tables, texts and pictures
        return RuntimeRequirements(
            internet_before_load=False, network_before_load=False,
            requires_internet=False, requires_network=False,
            no_internet_fallback=True, no_network_fallback=True)

    @property
    def curriculum_dir(self):
        return join(dirname(__file__), "curriculum")

    @property
    def locale_root(self):
        return join(dirname(__file__), "locale")

    def initialize(self):
        super().initialize()
        self._last_skill = None
        self.add_event("mycroft.skill.handler.start", self.handle_skill_used)
        self.register_intent_file("inspect_all.intent", self.handle_inspect_all)
        self.register_intent_file("inspect_last.intent", self.handle_inspect_last)

    def make_engines(self):
        engines = all_engines()
        for e in engines:
            e.place = lambda: self.country()     # asked each time: the location can change
        return engines

    # ---- where the assistant is ------------------------------------------------
    def country(self) -> str:
        """The country code from mycroft.conf's location, lower case – "" when
        nobody chose a place (teacher-core's place(): OpenVoiceOS' default
        location isn't anybody's)."""
        place = self.place()
        return place.country.lower() if place and place.country else ""

    # ---- how values are said and written ------------------------------------------
    def _words(self, lang) -> Renderer:
        if not hasattr(self, "_renderers"):
            self._renderers = {}
        if lang not in self._renderers:
            self._renderers[lang] = Renderer(lang, [self.locale_root], self.say_value)
        return self._renderers[lang]

    def _countries(self, lang) -> dict:
        if not hasattr(self, "_country_names"):
            self._country_names = {}
        if lang not in self._country_names:
            names = {}
            d = lang_dir(self.locale_root, lang) or lang_dir(self.locale_root, "en-US")
            path = find_file(d, "countries.value") if d else None
            if path:
                with open(path, encoding="utf-8") as f:
                    for line in f:
                        if "," in line:
                            code, name = line.strip().split(",", 1)
                            names[code] = name
            self._country_names[lang] = names
        return self._country_names[lang]

    def _choice_name(self, words, value):
        for key in CHOICE_NAMES:
            if words.has(key.format(value)):
                return words.line(key.format(value))
        return None

    def say_value(self, value, field, lang):
        words = self._words(lang)
        if field in NAMED and isinstance(value, str) and words.has(NAMED[field] + value):
            return words.line(NAMED[field] + value)
        if field == "action" and isinstance(value, str) and "/" in value:
            action, work = value.split("/", 1)
            return words.line("action_" + action, {"it": work})
        if field in PLACES and isinstance(value, str):
            kind = law.where_kind(value)
            if kind == "unknown":
                return words.line("place_unknown")
            return words.line("place_" + ("country" if kind == "country" else kind), {"country": value})
        if field == "country" and isinstance(value, str):
            return self._countries(lang).get(value.lower(), value.upper())
        if field == "choices" and isinstance(value, list):
            names = [self._choice_name(words, v) or str(v) for v in value]
            return names[0] if len(names) < 2 else f'{", ".join(names[:-1])} {words.line("word_or")} {names[-1]}'
        if field == "family" and isinstance(value, str):
            return board.TALLY_LABELS.get(value, value)
        if field in ("answer", "mark", "given") and isinstance(value, str):
            return self._choice_name(words, value)
        return None

    def write_value(self, value, field, lang):
        if field == "license" and value in law.LICENSES:
            return law.LICENSES[value]["written"]
        if field in ("software", "component", "project") and value in law.SOFTWARE:
            return law.SOFTWARE[value]["written"]
        if field in ("a", "b", "first", "later") and value in law.HISTORY:
            return law.HISTORY[value]["written"]
        if field in ("mark", "given", "answer") and value in MARK_WRITTEN:
            return MARK_WRITTEN[value]
        if field == "choices" and isinstance(value, list) and all(v in MARK_WRITTEN for v in value):
            return " · ".join(MARK_WRITTEN[v] for v in value)
        return None

    def draw_board(self, b):
        return board.svg(b)

    # ---- the licence inspector --------------------------------------------------------
    def handle_skill_used(self, message):
        """Remember the last skill that handled something (not this one)."""
        sid = (message.context or {}).get("skill_id") or (message.data or {}).get("skill_id")
        if sid and sid != self.skill_id:
            self._last_skill = sid

    def inspection(self, r) -> list:
        """What the assistant is made of, said: how many packages, and the families."""
        counts = inspector.tally()
        total = sum(counts.values())
        rows = sorted(((f, n) for f, n in counts.items() if f not in ("other", "unknown")), key=lambda kv: -kv[1])
        parts = [r.line("inspect_part", {"n": n, "family": f}) for f, n in rows[:5]]
        copyleft = sum(n for f, n in counts.items() if inspector.KIND.get(f) in ("strong", "network", "weak"))
        lines = [r.line("inspect_all", {"count": total, "families": r.join(parts)}),
                 r.line("inspect_kinds", {"copyleft": copyleft, "permissive": sum(
                     n for f, n in counts.items() if inspector.KIND.get(f) == "permissive")})]
        if counts.get("unknown") or counts.get("other"):
            lines.append(r.line("inspect_rest", {"n": counts.get("unknown", 0) + counts.get("other", 0)}))
        return lines, counts

    def handle_inspect_all(self, message):
        r = self._teacher().renderer
        lines, counts = self.inspection(r)
        self._show_svg(board.tally_svg(counts))
        for line in lines:
            self.say(line)
        self.offer_lesson(r, "copyleft")

    def handle_inspect_last(self, message):
        r = self._teacher().renderer
        if not self._last_skill:
            self.say(r.line("inspect_last_none"))
            return
        found = inspector.skill_package(self._last_skill)
        if not found or not found[1]:
            self.say(r.line("inspect_last_unknown", {"skill": self._last_skill.split(".")[0]}))
            return
        name, text = found
        fam = inspector.family(text)
        self.say(r.line("inspect_last", {"package": name, "license_text": text}))
        if fam in inspector.KIND:
            self.say(r.line("inspect_kind_" + inspector.KIND[fam]))
        self.offer_lesson(r, "copyleft")

    def offer_lesson(self, r, eid):
        if self.ask_yesno(r.line("qa_offer_practise")) == "yes":
            self.then_learn({"offer_data": {"eid": eid}})

    # ---- answers -------------------------------------------------------------------
    def _phrases(self, name, lang=None):
        return [p.lower() for p in (self.voc_list(name, lang) or []) if p.strip()]

    def _found(self, said: str, name: str, lang=None) -> list:
        """Where the phrases of ``name``.voc are in ``said`` (normalised): [(at, phrase)]."""
        out = []
        for phrase in self._phrases(name, lang):
            at = said.rfind(_norm(phrase))
            if at >= 0:
                out.append((at, phrase))
        return out

    def parse_answer(self, utterance, problem, lang):
        """Gratis, free, both or neither; a Creative Commons mark (yes and no
        are teacher-core's)."""
        if problem is None or not problem.choices or set(problem.choices) == {"yes", "no"}:
            return super().parse_answer(utterance, problem, lang)
        said = _norm(utterance)
        choices = list(problem.choices)
        for first in ("neither", "both"):     # "hverken gratis eller fri", "både gratis og fri"
            if first in choices and self._found(said, f"choice_{first}", lang):
                return first
        found = []
        for choice in choices:
            for at, phrase in self._found(said, f"choice_{choice}", lang):
                found.append((at, len(phrase), choice))
        # the longest phrase wins where they overlap: "free of charge" is gratis, not free
        kept = []
        for at, size, choice in sorted(found, key=lambda f: -f[1]):
            if not any(a <= at < a + s or at <= a < at + size for a, s, _ in kept):
                kept.append((at, size, choice))
        named = {c for _, _, c in kept}
        if {"gratis", "free"} <= named and "both" in choices:
            return "both"
        return max(kept)[2] if kept else None

    # ---- questions asked of the whole assistant (common query) ------------------------
    def license_in(self, said: str):
        """The licence named in a sentence (normalised), or None: "cc by nc",
        "creative commons kreditering ikke kommerciel", "public domain"."""
        if self._found(said, "lic_public_domain"):
            return "public_domain"
        if self._found(said, "lic_all_rights"):
            return "all_rights"
        if not self._found(said, "cc"):
            return None
        if self._found(said, "choice_cc0"):
            return "cc0"
        marks = [m for m in ("by", "nc", "sa", "nd") if self._found(said, f"choice_{m}")]
        if not marks:
            return None
        lic = "_".join(["by"] + [m for m in marks if m != "by"])
        return lic if lic in law.LICENSES else None

    def compat_in(self, said: str):
        """(component, project) when a sentence asks whether code under one
        licence may go into a project under another – or a closed program."""
        if not self._found(said, "may"):
            return None
        found = []
        for sw in law.SOFTWARE:
            for at, phrase in self._found(said, "sw_" + sw):
                found.append((at, len(phrase), sw))
        kept = []
        for at, size, sw in sorted(found, key=lambda f: -f[1]):
            if not any(a <= at < a + s or at <= a < at + size for a, s, _ in kept):
                kept.append((at, size, sw))
        named = [sw for _, _, sw in sorted(kept)]
        if len(named) >= 2 and named[1] in law.COMPAT["projects"]:
            return named[0], named[1]
        if len(named) == 1 and self._found(said, "closed"):
            return named[0], "closed"
        return None

    def action_in(self, said: str, work: str):
        sells, changes = bool(self._found(said, "sell")), bool(self._found(said, "change"))
        if self._found(said, "video") and work == "song":
            changes = True
        if sells and changes:
            return "sell_remix"
        if sells:
            return "tshirt" if self._found(said, "tshirt") or work not in law.FITS or \
                "sell_game" not in law.FITS[work] else "sell_game"
        if changes:
            return "video" if self._found(said, "video") and "video" in law.FITS[work] else "remix"
        if self._found(said, "tshirt"):
            return "tshirt" if "tshirt" in law.FITS[work] else None
        if self._found(said, "club"):
            return "club_site"
        if self._found(said, "share"):
            return "class_blog"
        return None

    def work_in(self, said: str) -> str:
        for work in ("song", "drawing", "photo", "story", "picture"):
            if self._found(said, f"work_{work}"):
                return work
        return "song" if self._found(said, "video") else "picture"

    def _answer(self, lines, conf, eid, drawing=None) -> Answer:
        """An answer (teacher-core's Answer), a line on the board for each part
        – the rule, where it applies, "not legal advice" – and "shall we
        practise it?" afterwards (then_learn)."""
        r = self._teacher().renderer
        a = Answer(r.line("topic_" + eid) if r.has("topic_" + eid) else r.line("subject"), conf=conf,
                   drawing=drawing)
        for line in lines:
            a.add(line)
        a.offer, a.then, a.offer_data = "qa_offer_practise", "learn", {"eid": eid}
        return a

    def answer_question(self, utterance):
        said = _norm(utterance)
        r = self._teacher().renderer
        for kind, eid in ABOUT.items():
            if self._found(said, f"about_{kind}"):
                return self._answer(self.about(kind, r), CONF_ABOUT, eid)
        compat = self.compat_in(said)
        if compat:
            p = self.engines["compatibility"].problem(*compat)
            # the reason starts with yes or no itself
            lines = [r.pair("step_" + s.key, s.data) for s in p.steps[1:]]
            return self._answer(lines + [r.pair("qa_not_advice")], CONF_MAY_I, "compatibility", p.drawing)
        lic = self.license_in(said)
        if lic:
            work = self.work_in(said)
            action = self.action_in(said, work) if self._found(said, "may") else None
            if action and action in law.FITS[work]:
                p = self.engines["may_i"].problem(work, lic, action)
                lines = [r.pair("qa_may_i_" + p.answer)]
                lines += [r.pair("step_" + s.key, s.data) for s in p.steps]
                lines.append(r.pair("qa_not_advice"))
            else:
                p = self.engines["may_i"].problem(work, lic, "class_blog")
                lines = [r.pair("step_means_" + lic), r.pair("step_" + p.steps[-1].key, p.steps[-1].data)]
            # the licence's marks (BY, NC, SA …) beside the text
            return self._answer(lines, CONF_MAY_I, "may_i", {"license": lic, "work": work})
        return None

    def about(self, kind: str, r) -> list:
        """[(said, written)] about a word: copyright, public domain, how long …"""
        country = self.country()
        if kind in ("how_long", "public_domain"):
            lines = [r.pair("qa_about_public_domain")] if kind == "public_domain" else []
            if law.known(country):
                term = law.REGIONS[law.region_of(country)]["term"]
                lines.append(r.pair("qa_how_long", {"where": country, "term": term}))
            else:
                lines.append(r.pair("qa_how_long_unknown"))
            return lines + [r.pair("qa_not_advice")]
        if kind == "made_of":
            return self.inspection(r)[0]
        lines = [r.pair("qa_about_" + kind)]
        if kind == "copyright":
            lines.append(r.pair(f"step_where_berne_{law.where_kind(country)}", {"where": country}))
        return lines

    def then_learn(self, data):
        """Yes to "shall we practise it?": a lesson in that topic."""
        eid = (data.get("offer_data") or {}).get("eid")
        learner = self._learner() if eid in self.engines else None
        if learner:
            self.run(Lesson(self._teacher(), learner, eid))
