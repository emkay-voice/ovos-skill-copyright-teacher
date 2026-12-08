"""The Copyright Teacher's engines. They know no language: ids in, ids out –
the teacher's dialogs say them. The answers come from the tables in law/.

Level 1 ("Who owns a drawing?", ages 6–9): mine and borrow_copy_share.
Level 2 ("May I use it?", ages 10–13): copyright_basics, how_long (public
domain), cc_marks, may_i and free_or_gratis.
Level 3 ("Free software and open source", 14–18): history, four_freedoms,
copyleft, where_in_world and world.
Level 4 (practice, adults and developers): compatibility, practice,
data_models and ip_kind.
"""
from .how_long import HowLong
from .level1 import BorrowCopyShare, Mine
from .level4 import Compatibility, DataModels, IPKind, Practice
from .level3 import Copyleft, FourFreedoms, History, WhereInWorld, World
from .marks import CCMarks
from .may_i import MayI
from .statements import Basics, FreeOrGratis

#: in the order they are taught
ORDER = ["mine", "borrow_copy_share", "copyright_basics", "how_long", "cc_marks", "may_i", "free_or_gratis",
         "four_freedoms", "copyleft", "history", "where_in_world", "world",
         "ip_kind", "compatibility", "practice", "data_models"]


def all_engines():
    return [Mine(), BorrowCopyShare(), Basics(), HowLong(), CCMarks(), MayI(), FreeOrGratis(),
            FourFreedoms(), Copyleft(), History(), WhereInWorld(), World(),
            IPKind(), Compatibility(), Practice(), DataModels()]
