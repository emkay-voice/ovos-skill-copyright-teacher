"""The Copyright Teacher's engines. They know no language: ids in, ids out –
the teacher's dialogs say them. The answers come from the tables in law/.

Level 2 ("May I use it?", ages 10–13): copyright_basics, how_long (public
domain), cc_marks, may_i and free_or_gratis.
"""
from .how_long import HowLong
from .marks import CCMarks
from .may_i import MayI
from .statements import Basics, FreeOrGratis

#: in the order they are taught
ORDER = ["copyright_basics", "how_long", "cc_marks", "may_i", "free_or_gratis"]


def all_engines():
    return [Basics(), HowLong(), CCMarks(), MayI(), FreeOrGratis()]
