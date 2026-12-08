"""Level 3 ("free software and open source", ages 14–18): the history from
GNU to today, the four freedoms, copyleft or permissive, where in the world
a book is free – and how copyright works across the world, AI included.

The answers come from the tables in law/: history.yaml, software.yaml and
places.yaml.
"""
from ovos_teacher_core.engine import BOTH, CHOICE, VOICE, Param, Problem, Step

from .. import law
from .base import NO, YES, PlaceEngine

EVENTS = sorted(law.HISTORY, key=lambda e: law.HISTORY[e]["year"])
SOFTWARE = list(law.SOFTWARE)


class History(PlaceEngine):
    """What came first? Two events from GNU (1983) to Mycroft (2015)."""
    id = "history"
    grade_from, grade_to = "g7", "g10"
    voice_fit = BOTH
    params = [Param("events", "list", EVENTS, choices=EVENTS)]
    levels = []   # curriculum/levels/history.yaml

    def make(self, params, rng):
        events = list(params["events"])
        while True:
            a, b = rng.sample(events, 2)
            if law.HISTORY[a]["year"] != law.HISTORY[b]["year"]:
                break
        first = min((a, b), key=lambda e: law.HISTORY[e]["year"])
        later = b if first == a else a
        data = {"a": a, "b": b, "first": first, "later": later, "choices": [a, b],
                "first_year": law.HISTORY[first]["year"], "later_year": law.HISTORY[later]["year"]}
        p = Problem(question="history", data=data, answer=first, kind=CHOICE, choices=[a, b],
                    display=f"{law.HISTORY[a]['written']} · {law.HISTORY[b]['written']}",
                    drawing={"scene": "timeline", "events": [a, b]},
                    steps=[Step("event_" + first, data), Step("event_" + later, data), Step("came_first", data)],
                    hints=[Step("hint_history", data)])
        p.add_mistake(later, "history_order")
        return p


class FourFreedoms(PlaceEngine):
    """Which of the four freedoms is it? 0 run, 1 study and change, 2 share
    copies, 3 share your changes (https://www.gnu.org/philosophy/free-sw.html)."""
    id = "four_freedoms"
    grade_from, grade_to = "g7", "g10"
    voice_fit = BOTH
    FREEDOMS = ["f_run", "f_study", "f_share", "f_improve"]
    #: situation -> the freedom it uses
    BANK = {"any_purpose": "f_run", "school_and_games": "f_run", "read_code": "f_study", "fix_bug": "f_study",
            "copy_friend": "f_share", "give_class": "f_share", "faster_for_all": "f_improve",
            "translate_all": "f_improve"}
    params = []
    levels = []   # curriculum/levels/four_freedoms.yaml

    def make(self, params, rng):
        sid = rng.choice(sorted(self.BANK))
        freedom = self.BANK[sid]
        data = {"freedom_case": sid, "choices": list(self.FREEDOMS), "freedom": freedom}
        p = Problem(question="four_freedoms", data=data, answer=freedom, kind=CHOICE, choices=list(self.FREEDOMS),
                    display="0 · 1 · 2 · 3", drawing={"scene": "doors"},
                    steps=[Step("why_freedom_" + sid, data), Step("freedom_" + freedom, data)],
                    hints=[Step("hint_freedoms", data)])
        if freedom == "f_share":
            p.add_mistake("f_improve", "share_or_improve", nearly=True)
        if freedom == "f_improve":
            p.add_mistake("f_share", "share_or_improve", nearly=True)
        return p


class Copyleft(PlaceEngine):
    """Copyleft or permissive – and may a company build it into a closed
    program it sells? From law/software.yaml."""
    id = "copyleft"
    grade_from, grade_to = "g8", "g10"
    voice_fit = VOICE
    params = [Param("licenses", "list", ["mit", "apache_2", "gpl_3", "bsd_3"], choices=SOFTWARE),
              Param("ask", "list", ["kind"], choices=["kind", "closed"]),
              Param("weak", "bool", False)]   # "weak copyleft" as an answer of its own
    levels = []   # curriculum/levels/copyleft.yaml

    def make(self, params, rng):
        lic = rng.choice(params["licenses"])
        ask = rng.choice(params["ask"])
        sw = law.SOFTWARE[lic]
        data = {"software": lic, "where": self.country()}
        steps = [Step("sw_" + lic, data)]
        if ask == "kind":
            kind = sw["kind"]
            answer = "permissive" if kind == "permissive" else ("weak" if kind == "weak" and params["weak"]
                                                                else "copyleft")
            choices = ["copyleft", "weak", "permissive"] if params["weak"] else ["copyleft", "permissive"]
            data["choices"] = choices
            steps.append(Step("kind_" + kind, data))
            steps.append(self.where_step("software", self.country()))
            p = Problem(question="copyleft_kind", data=data, answer=answer, kind=CHOICE, choices=choices,
                        display=sw["written"] + " ?", drawing={"scene": "software", "licenses": [lic]},
                        steps=steps, hints=[Step("hint_copyleft", data)])
            if answer == "weak":
                p.add_mistake("copyleft", "weak_is_copyleft", nearly=True)
            return p
        ok = sw["closed_ok"]
        steps.append(Step(("closed_yes_" if ok else "closed_no_") + sw["kind"], data))
        steps.append(self.where_step("software", self.country()))
        return Problem(question="copyleft_closed", data=data, answer=YES if ok else NO, kind=CHOICE,
                       choices=[YES, NO], display=sw["written"] + " ?",
                       drawing={"scene": "software", "licenses": [lic], "closed": True},
                       steps=steps, hints=[Step("hint_copyleft", data)])


#: countries "where in the world?" compares with – one from each kind of rule
ELSEWHERE = ["us", "gb", "de", "ca", "jp", "in", "cn", "za", "br"]


class WhereInWorld(PlaceEngine):
    """The same book, another country: is it free there? And here? The
    answer can change from country to country."""
    id = "where_in_world"
    grade_from, grade_to = "g8", "g10"
    voice_fit = VOICE
    params = []
    levels = []   # curriculum/levels/where_in_world.yaml

    def make(self, params, rng):
        year, home = self.year(), self.country()
        here = law.region_of(home) if law.known(home) else None
        others = [c for c in ELSEWHERE if law.region_of(c) != here]
        other = rng.choice(others)
        died = year - rng.randint(48, 80)
        published = died - rng.randint(5, 40)
        return self.problem(other, home, died, published, year)

    def problem(self, other, home, died, published, year):
        region = law.region_of(other)
        free_year = law.free_from(region, died, published)
        free = year >= free_year
        data = {"other": other, "where": home, "died": died, "published": published, "year": year,
                "term": law.REGIONS[region]["term"], "free_year": free_year}
        steps = [Step("abroad_rule", data)]
        rule = law.REGIONS[region]
        if rule.get("us") and published < 1978:
            steps.append(Step("us_published", data))
        elif rule.get("died_before") and died < rule["died_before"]:
            data.update(before=rule["died_before"], old_term=rule["old_term"])
            steps.append(Step("old_rule", data))
        steps.append(Step("abroad_free" if free else "abroad_not_free", data))
        if law.known(home):
            home_region = law.region_of(home)
            home_free = law.is_free(home_region, died, year, published)
            data.update(home_term=law.REGIONS[home_region]["term"],
                        home_free_year=law.free_from(home_region, died, published))
            steps.append(Step("home_same" if home_free == free else
                              ("home_free" if home_free else "home_not_free"), data))
        else:
            steps.append(Step("home_unknown", data))
        p = Problem(question="where_in_world", data=data, answer=YES if free else NO, kind=CHOICE,
                    choices=[YES, NO], display=f"† {died} · {other.upper()} ?", steps=steps,
                    hints=[Step("hint_where_in_world", data)])
        p.add_mistake(NO if free else YES, "counted_wrong")
        return p


class World(PlaceEngine):
    """Yes or no about copyright across the world: layers of rules, fair use
    and the EU's exceptions, and AI – where law and opinions are still on the move."""
    id = "world"
    grade_from, grade_to = "g8", "g10"
    voice_fit = VOICE
    #: id -> (right answer, in the basic set)
    BANK = {
        "berne_min": (YES, True),         # Berne sets a minimum: life + 50
        "same_term": (NO, True),          # copyright lasts equally long everywhere
        "fair_use_us": (YES, True),       # in the USA "fair use" can allow some uses without asking
        "fair_use_eu": (NO, True),        # the EU has one general fair-use rule
        "eu_list": (YES, True),           # EU countries have a list of exceptions: quotation, teaching, parody
        "licence_same": (YES, False),     # a licence's text is the same everywhere
        "ai_settled": (NO, False),        # everyone agrees on training AI on works without asking
        "ai_differs": (YES, False),       # AI and copyright rules can differ between countries
        "eu_tdm_optout": (YES, False),    # in the EU a rightsholder can say no to commercial text and data mining
        "us_ai_human": (YES, False),      # US Copyright Office: wholly AI-made material isn't protected
    }
    params = [Param("set", "choice", "basic", choices=["basic", "more"])]
    levels = []   # curriculum/levels/world.yaml

    def make(self, params, rng):
        pool = [k for k, (_, basic) in self.BANK.items() if basic or params["set"] == "more"]
        sid = rng.choice(sorted(pool))
        key = f"world_{sid}"
        data = {"where": self.country()}
        return Problem(question=key, data=data, answer=self.BANK[sid][0], kind=CHOICE, choices=[YES, NO],
                       display="?", steps=[Step("why_" + key, data), self.where_step("world", self.country())])
