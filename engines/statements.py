"""Copyright in yes-or-no questions, and "free or gratis?".

In English "free" means both "costs nothing" and "you may": in Danish there
are two words, gratis and fri – the teacher uses that to explain that free
software is about freedom, not price.
"""
from ovos_teacher_core.engine import CHOICE, VOICE, Param, Problem, Step

from .base import NO, YES, PlaceEngine

GRATIS, FRI, BOTH_, NEITHER = "gratis", "free", "both", "neither"


class Basics(PlaceEngine):
    """Who owns what you make, and what you may do with what others make.
    The rules are the same nearly everywhere, through the Berne Convention –
    and the answer says so."""
    id = "copyright_basics"
    grade_from, grade_to = "g4", "g10"
    voice_fit = VOICE
    #: id -> (right answer, in the basic set)
    BANK = {
        "apply": (NO, True),            # you must apply for copyright before your drawing is protected
        "yours": (YES, True),           # you decide over the drawing you made
        "google": (NO, True),           # found with Google: you may use it
        "credit_enough": (NO, True),    # saying who made it is always enough
        "forever": (NO, True),          # copyright lasts forever
        "friend_drawing": (NO, True),   # put a friend's drawing online without asking
        "idea": (NO, False),            # an idea alone ("a story about a dragon") is protected
        "old_free": (YES, False),       # works whose copyright has run out may be used by everyone
        "bought_book": (NO, False),     # a book you bought may be copied and the copies sold
        "cc_owner": (YES, False),       # who puts a CC licence on a work still owns it
        "cc0": (YES, False),            # CC0: everyone may use it without asking
        "pay_free": (YES, False),       # free software may cost money
    }
    params = [Param("set", "choice", "basic", choices=["basic", "more"])]
    levels = []   # curriculum/levels/copyright_basics.yaml

    def make(self, params, rng):
        pool = [k for k, (_, basic) in self.BANK.items() if basic or params["set"] == "more"]
        sid = rng.choice(sorted(pool))
        key = f"basics_{sid}"
        data = {"where": self.country()}
        return Problem(question=key, data=data, answer=self.BANK[sid][0], kind=CHOICE, choices=[YES, NO],
                       display="?", steps=[Step("why_" + key, data), self.where_step("berne", self.country())])


class FreeOrGratis(PlaceEngine):
    """Something you can get: is it gratis (costs nothing), free (you may
    see, change and share it), both or neither?"""
    id = "free_or_gratis"
    grade_from, grade_to = "g4", "g10"
    voice_fit = VOICE
    #: id -> (costs nothing, free as in freedom, in the basic set)
    BANK = {
        "ad_game": (True, False, True),        # a game app that costs nothing, with ads, secret code
        "linux": (True, True, True),           # Linux
        "emkay": (True, True, True),           # Emkay
        "shop_game": (False, False, True),     # a game you buy; nobody may see the code
        "paid_support": (False, True, False),  # free software a company sells with help and updates
        "wikipedia": (True, True, False),      # Wikipedia's texts (CC BY-SA)
        "freeware": (True, False, False),      # a drawing program you may download, not change or pass on
        "office_paid": (False, False, False),  # an office program you pay for each year
    }
    CHOICES = [GRATIS, FRI, BOTH_, NEITHER]
    params = [Param("set", "choice", "basic", choices=["basic", "more"])]
    levels = []   # curriculum/levels/free_or_gratis.yaml

    def make(self, params, rng):
        pool = [k for k, (*_, basic) in self.BANK.items() if basic or params["set"] == "more"]
        thing = rng.choice(sorted(pool))
        gratis, free, _ = self.BANK[thing]
        answer = BOTH_ if gratis and free else GRATIS if gratis else FRI if free else NEITHER
        data = {"thing": thing}
        p = Problem(question="free_or_gratis", data=data, answer=answer, kind=CHOICE, choices=list(self.CHOICES),
                    display="gratis? fri?", steps=[Step("why_thing_" + thing, data)],
                    hints=[Step("hint_free_or_gratis", data)])
        if answer == BOTH_:
            p.add_mistake(GRATIS, "only_gratis", nearly=True)
            p.add_mistake(FRI, "only_free", nearly=True)
        if answer == GRATIS:
            p.add_mistake(BOTH_, "gratis_is_not_free")
        return p
