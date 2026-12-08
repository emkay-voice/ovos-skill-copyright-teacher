"""Level 1 ("who owns a drawing?", ages 6–9): what you make is yours, ask
before you use what others made and say who made it – and the difference
between borrowing, copying and sharing."""
from ovos_teacher_core.engine import CHOICE, VOICE, Param, Problem, Step

from .base import NO, YES, PlaceEngine

BORROW, COPY, SHARE = "borrow", "copy", "share"


class Mine(PlaceEngine):
    """Yes or no about what children make and what others made."""
    id = "mine"
    grade_from, grade_to = "k", "g3"
    voice_fit = VOICE
    #: id -> (right answer, in the basic set, the kind of work on the board)
    BANK = {
        "my_drawing": (YES, True, "drawing"),       # Ida drew a horse: is it her drawing?
        "my_song": (YES, True, "song"),             # Emil made up a song: may he decide who hears it?
        "my_name_on": (NO, True, "drawing"),        # may you write your name on Emil's drawing?
        "ask_first": (YES, True, "drawing"),        # ask Emil before you use his drawing in your book?
        "say_who": (YES, True, "story"),            # good to say who made it?
        "just_take": (NO, True, "drawing"),         # take Ida's drawing home without asking?
        "seen_online": (NO, False, "picture"),      # a picture online is free because you can see it?
        "own_dragon": (YES, False, "drawing"),      # may you draw your own dragon although Emil drew one?
        "maker_decides": (YES, False, "song"),      # the one who made it decides if it is shared?
        "sharing_good": (YES, False, "story"),      # sharing is good – when it is yours or you got a yes?
    }
    params = [Param("set", "choice", "basic", choices=["basic", "more"])]
    levels = []   # curriculum/levels/mine.yaml

    def make(self, params, rng):
        pool = [k for k, (_, basic, _w) in self.BANK.items() if basic or params["set"] == "more"]
        sid = rng.choice(sorted(pool))
        right, _, work = self.BANK[sid]
        key = f"mine_{sid}"
        data = {"where": self.country()}
        return Problem(question=key, data=data, answer=right, kind=CHOICE, choices=[YES, NO], display="?",
                       drawing={"scene": "maker", "work": work},
                       steps=[Step("why_" + key, data), self.where_step("kids", self.country())])


class BorrowCopyShare(PlaceEngine):
    """Is it borrowing, copying or sharing?"""
    id = "borrow_copy_share"
    grade_from, grade_to = "g1", "g3"
    voice_fit = VOICE
    #: id -> (what it is, in the basic set)
    BANK = {
        "book_back": (BORROW, True),     # you take Emil's book home and give it back the next day
        "crayons": (BORROW, True),       # you use Ida's crayons and give them back
        "trace": (COPY, True),           # you trace Emil's drawing, line by line
        "photo_story": (COPY, False),    # you take a photo of Ida's story so you have it yourself
        "class_wall": (SHARE, True),     # you put your drawing up so the whole class can see it
        "send_song": (SHARE, False),     # you send your song to your grandmother
        "online": (SHARE, False),        # you put your story on the internet
        "print_two": (COPY, False),      # you print your friend's picture twice
    }
    CHOICES = [BORROW, COPY, SHARE]
    params = [Param("set", "choice", "basic", choices=["basic", "more"])]
    levels = []   # curriculum/levels/borrow_copy_share.yaml

    def make(self, params, rng):
        pool = [k for k, (_, basic) in self.BANK.items() if basic or params["set"] == "more"]
        sid = rng.choice(sorted(pool))
        kind = self.BANK[sid][0]
        data = {"situation": sid, "choices": list(self.CHOICES)}
        return Problem(question="borrow_copy_share", data=data, answer=kind, kind=CHOICE,
                       choices=list(self.CHOICES), display="?", drawing={"scene": "bcs"},
                       steps=[Step("why_situation_" + sid, data), Step("idea_" + kind, data)],
                       hints=[Step("hint_borrow_copy_share", data)])
