"""The Creative Commons puzzle: four marks that click together into a
licence – BY, SA, NC and ND – and CC0. Which mark means what?"""
from ovos_teacher_core.engine import BOTH, CHOICE, Param, Problem, Step

from .base import PlaceEngine

MARKS = ["by", "sa", "nc", "nd", "cc0"]


class CCMarks(PlaceEngine):
    id = "cc_marks"
    grade_from, grade_to = "g4", "g10"
    voice_fit = BOTH
    params = [Param("marks", "list", ["by", "sa", "nc", "nd"], choices=MARKS)]
    levels = []   # curriculum/levels/cc_marks.yaml

    def make(self, params, rng):
        mark = rng.choice(params["marks"])
        data = {"meaning": mark, "mark": mark, "choices": list(params["marks"])}
        p = Problem(question="cc_mark", data=data, answer=mark, kind=CHOICE, choices=list(params["marks"]),
                    display="CC ?", drawing={"marks": list(params["marks"])},
                    steps=[Step("mark_is", data), Step("why_mark_" + mark, data), Step("same_everywhere", data)],
                    hints=[Step("hint_mark_" + mark, data)])
        for other in params["marks"]:
            if other != mark:
                p.add_mistake(other, "mark_mixup")
        return p
