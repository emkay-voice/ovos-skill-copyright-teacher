"""How long does copyright last – where you live? An author wrote a book and
died in a given year: is the book free now? The answer is worked out from
the country table (law/places.yaml) for the assistant's own country; when the
country is unknown, only books that are free – or protected – everywhere are
asked about, and the teacher says the rules may be different where you live.
"""
from ovos_teacher_core.engine import CHOICE, VOICE, Param, Problem, Step

from .. import law
from .base import NO, YES, PlaceEngine


class HowLong(PlaceEngine):
    id = "how_long"
    grade_from, grade_to = "g4", "g10"
    voice_fit = VOICE
    params = [Param("near", "bool", False)]   # near the year it becomes free: harder
    levels = []   # curriculum/levels/how_long.yaml

    def make(self, params, rng):
        year, country = self.year(), self.country()
        if not law.known(country):
            if rng.random() < 0.5:
                died = year - 101 - rng.randint(0, 150)
            else:
                died = year - rng.randint(5, 49)
            return self.problem(died, died - rng.randint(5, 40), year, country)
        region = law.region_of(country)
        term = law.REGIONS[region]["term"]
        if params["near"]:
            died = year - term - 1 + rng.randint(-4, 4)
        elif rng.random() < 0.5:
            died = year - term - 1 - rng.randint(10, 150)
        else:
            died = year - rng.randint(5, term - 5)
        return self.problem(died, died - rng.randint(5, 40), year, country)

    def problem(self, died: int, published: int, year: int, country: str) -> Problem:
        data = {"died": died, "published": published, "year": year, "where": country}
        if not law.known(country):
            free = law.free_everywhere(died, year)
            steps = [Step("term_unknown", data),
                     Step("unknown_free" if free else "unknown_not_free", data)]
            return Problem(question="how_long_unknown", data=data, answer=YES if free else NO, kind=CHOICE,
                           choices=[YES, NO], display=f"† {died} → ?", steps=steps,
                           drawing={"scene": "term", "died": died, "year": year, "term": None},
                           hints=[Step("hint_unknown", data)])
        region = law.region_of(country)
        rule = law.REGIONS[region]
        free_year = law.free_from(region, died, published)
        data.update(term=rule["term"], free_year=free_year, before=rule.get("died_before") or 0,
                    old_term=rule.get("old_term") or 0)
        steps = [Step("term_rule", data)]
        if rule.get("us") and published < 1978:
            steps.append(Step("us_published", data))
        elif rule.get("died_before") and died < rule["died_before"]:
            steps.append(Step("old_rule", data))
        free = law.is_free(region, died, year, published)
        steps.append(Step("free_since" if free else "free_year", data))
        steps.append(Step("is_free" if free else "not_free_yet", data))
        p = Problem(question="how_long", data=data, answer=YES if free else NO, kind=CHOICE,
                    choices=[YES, NO], display=f"† {died}", steps=steps,
                    drawing={"scene": "term", "died": died, "year": year, "term": rule["term"]},
                    hints=[Step("hint_add_years", data)])
        p.add_mistake(NO if free else YES, "counted_wrong")
        return p
