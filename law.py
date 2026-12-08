"""The rules, from the tables in law/: what a licence allows, how long
copyright lasts where, and where the assistant is.

Nothing here knows a language: it gives ids and numbers, and the teacher's
dialogs say them. The rules are the general ones, in broad strokes – the
teacher never gives legal advice.
"""
from dataclasses import dataclass, field
from os.path import dirname, join
from typing import List, Optional

import yaml

HERE = join(dirname(__file__), "law")

with open(join(HERE, "licenses.yaml"), encoding="utf-8") as f:
    LICENSES = yaml.safe_load(f)
with open(join(HERE, "places.yaml"), encoding="utf-8") as f:
    _PLACES = yaml.safe_load(f)
REGIONS = _PLACES["regions"]
COUNTRIES = _PLACES["countries"]
with open(join(HERE, "software.yaml"), encoding="utf-8") as f:
    _SOFTWARE = yaml.safe_load(f)
SOFTWARE = _SOFTWARE["licenses"]
COMPAT = _SOFTWARE["compat"]
with open(join(HERE, "history.yaml"), encoding="utf-8") as f:
    HISTORY = yaml.safe_load(f)

#: the countries of the EU, and of the EEA outside it
EU = sorted(c for c, r in COUNTRIES.items() if r == "eu")
EEA = sorted(c for c, r in COUNTRIES.items() if r == "eea")


# ---- where the assistant is ----------------------------------------------------

def country_from_config(config) -> str:
    """The country code from mycroft.conf's location, lower case – or "" when
    there is none. The teacher's language says nothing about the country."""
    try:
        code = config["location"]["city"]["state"]["country"]["code"]
    except (KeyError, TypeError):
        return ""
    return str(code or "").strip().lower()


def region_of(country: str) -> str:
    """The region whose rules apply: "eu", "eea", "us" … or "berne" (the
    international minimum) for a country the table doesn't know."""
    return COUNTRIES.get((country or "").lower(), "berne")


def known(country: str) -> bool:
    return (country or "").lower() in COUNTRIES


def where_kind(country: str) -> str:
    """How an answer says where it applies: "eu" (in Denmark and the rest of
    the EU), "eea", "country" (in the USA) or "unknown"."""
    if not known(country):
        return "unknown"
    region = region_of(country)
    return region if region in ("eu", "eea") else "country"


# ---- May I? ----------------------------------------------------------------------

@dataclass(frozen=True)
class Action:
    """Something one wants to do with a work."""
    commercial: bool = False     # to earn money with it
    changes: bool = False        # it is changed (music put to a video counts)


ACTIONS = {
    "class_blog": Action(),                                # put it on the class blog, unchanged
    "club_site": Action(),                                 # the football club's website, unchanged
    "remix": Action(changes=True),                         # draw on it / change it, then share it
    "video": Action(changes=True),                         # music in a video you share
    "tshirt": Action(commercial=True),                     # print it on t-shirts you sell
    "sell_game": Action(commercial=True),                  # use it in a game you sell
    "sell_remix": Action(commercial=True, changes=True),   # change it and sell the result
}

#: which actions fit which work ("video" is for music; a picture in a game)
FITS = {
    "picture": ["class_blog", "club_site", "remix", "tshirt", "sell_game", "sell_remix"],
    "drawing": ["class_blog", "club_site", "remix", "tshirt", "sell_game", "sell_remix"],
    "photo": ["class_blog", "club_site", "remix", "tshirt", "sell_game", "sell_remix"],
    "song": ["class_blog", "club_site", "video", "remix", "sell_game", "sell_remix"],
    "story": ["class_blog", "club_site", "remix", "sell_remix"],
}


@dataclass
class Ruling:
    """The answer to "may I?" and why: ``because`` the reasons in order
    (licence-property ids), ``conditions`` what you must do when it is allowed."""
    allowed: bool
    because: List[str] = field(default_factory=list)
    conditions: List[str] = field(default_factory=list)


def may_i(license_id: str, action_id: str) -> Ruling:
    """What licence ``license_id`` says about ``action_id`` – worked out from
    the licence table only."""
    lic, act = LICENSES[license_id], ACTIONS[action_id]
    if lic.get("permission"):
        return Ruling(False, ["ask_permission"])
    blocks = []
    if act.commercial and not lic["commercial"]:
        blocks.append("not_commercial")
    if act.changes and not lic["changes"]:
        blocks.append("no_changes")
    if blocks:
        return Ruling(False, blocks)
    conditions = []
    if lic["credit"]:
        conditions.append("credit")
    if lic["share_alike"] and act.changes:
        conditions.append("share_alike")
    if license_id == "public_domain":
        return Ruling(True, ["public_domain"], conditions)
    if license_id == "cc0":
        return Ruling(True, ["cc0"], conditions)
    return Ruling(True, ["license_allows"], conditions)


# ---- How long? -------------------------------------------------------------------

def free_from(region: str, died: int, published: Optional[int] = None) -> int:
    """The first year a known author's work is free in ``region`` (from 1
    January). In the United States a work published before 1978 goes by its
    publication: 95 years (then free from the 96th) – assumed renewed, as
    most well-known works were."""
    rule = REGIONS[region]
    after_death = died + rule["term"] + 1
    if rule.get("us") and published is not None and published < 1978:
        return published + 96
    before = rule.get("died_before")
    if before and died < before:
        # free under the old, shorter rule, and it stayed free
        return died + rule["old_term"] + 1
    return after_death


def is_free(region: str, died: int, year: int, published: Optional[int] = None) -> bool:
    return year >= free_from(region, died, published)


def free_everywhere(died: int, year: int) -> Optional[bool]:
    """For an unknown place: True when free in every country we know of (no
    country protects for more than 100 years after death), False when
    protected in every one (Berne's minimum, 50), None when it depends."""
    if year >= died + 101:
        return True
    if year < died + REGIONS["berne"]["term"] + 1:
        return False
    return None


# ---- software ------------------------------------------------------------------------

def compatible(component: str, project: str) -> bool:
    """May code under ``component`` go into a project published under
    ``project`` ("closed": code you don't share), the project keeping its
    licence? From the compatibility table in law/software.yaml."""
    return bool(COMPAT["projects"][project][component])


def compat_reason(component: str, project: str) -> str:
    """Why – a dialog name: the rule that decides it."""
    if component == project:
        return "same"
    kind = SOFTWARE[component]["kind"]
    if kind == "permissive":
        return "apache_gpl2" if (component, project) == ("apache_2", "gpl_2_only") else "permissive"
    if kind == "weak":
        return "weak"
    if project in ("closed", "mit", "apache_2"):
        return "copyleft_spreads"
    if component == "agpl_3":
        return "agpl_gpl3" if project == "gpl_3" else "gpl_versions"
    if component == "gpl_2_plus":
        return "or_later"
    return "gpl_versions"
