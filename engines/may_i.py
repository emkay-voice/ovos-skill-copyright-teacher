"""May I? A work, a licence and something you want to do with it – the
answer is worked out from the licence table (law/licenses.yaml), and the
"why" follows from the same table.

"You found a song online. It is CC BY-NC. May you use it in a video you put
online? And in a game you sell?"
"""
from ovos_teacher_core.engine import BOTH, CHOICE, Param, Problem, Step

from .. import law
from .base import NO, YES, PlaceEngine

WORKS = sorted(law.FITS)
LICENSES = list(law.LICENSES)
ACTIONS = list(law.ACTIONS)


class MayI(PlaceEngine):
    id = "may_i"
    grade_from, grade_to = "g4", "g10"
    voice_fit = BOTH
    params = [Param("licenses", "list", ["all_rights", "public_domain", "by"], choices=LICENSES),
              Param("actions", "list", ["class_blog", "tshirt"], choices=ACTIONS),
              Param("works", "list", WORKS, choices=WORKS)]
    levels = []   # curriculum/levels/may_i.yaml

    def make(self, params, rng):
        work = rng.choice(params["works"])
        actions = [a for a in params["actions"] if a in law.FITS[work]] or law.FITS[work][:1]
        action = rng.choice(actions)
        lic = rng.choice(params["licenses"])
        return self.problem(work, lic, action)

    def problem(self, work: str, lic: str, action: str) -> Problem:
        """The problem for one work, licence and action – also for a question
        asked of the assistant ("may I use a CC BY-NC picture on a t-shirt?")."""
        ruling = law.may_i(lic, action)
        country = self.country()
        act = law.ACTIONS[action]
        data = {"work": work, "it": work, "license": lic, "action": f"{action}/{work}", "where": country}
        steps = [Step("means_" + lic, data)]
        # music put to a video is a change, which isn't obvious: said when it matters
        steps += [Step("because_" + b + ("_video" if b == "no_changes" and action == "video" else ""), data)
                  for b in ruling.because]
        steps += [Step("cond_" + c, data) for c in ruling.conditions]
        scope = {"all_rights": "law", "public_domain": "term"}.get(lic, "license")
        steps.append(self.where_step(scope, country))
        hint_action = "commercial" if act.commercial else "changes" if act.changes else "plain"
        p = Problem(question="may_i", data=data, answer=YES if ruling.allowed else NO, kind=CHOICE,
                    choices=[YES, NO], display=law.LICENSES[lic]["written"] + " ?",
                    drawing={"license": lic, "work": work, "action": action},
                    steps=steps,
                    hints=[Step("step_means_" + lic, data), Step("hint_action_" + hint_action, data)])
        if ruling.allowed:
            p.add_mistake(NO, "too_careful")
        else:
            p.add_mistake(YES, "missed_" + ruling.because[0])
        return p
