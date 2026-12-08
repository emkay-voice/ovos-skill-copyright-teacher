"""The licence inspector: what the assistant is made of. It reads the licences
of the Python packages that are installed – their metadata, nothing fetched –
and sorts them into families: Apache, MIT, BSD, GPL, LGPL, AGPL, MPL …

"Which licence does the skill I just used have?" finds the package a skill
came from by its entry point (opm.skill / ovos.plugin.skill).
"""
import re
from collections import Counter
from importlib import metadata
from typing import Iterable, Optional

#: families, the most specific first: "LGPL" before "GPL"
FAMILIES = [
    ("agpl", r"\bagpl|affero"),
    ("lgpl", r"\blgpl|lesser general public|library general public"),
    ("gpl", r"\bgpl|general public license"),
    ("apache", r"apache"),
    ("mit", r"\bmit\b|expat"),
    ("bsd", r"\bbsd"),
    ("mpl", r"\bmpl|mozilla public"),
    ("isc", r"\bisc\b"),
    ("psf", r"\bpsf|python software foundation"),
    ("cc0", r"\bcc0|public domain|unlicense"),
]
#: how each family is in software.yaml's terms
KIND = {"agpl": "network", "gpl": "strong", "lgpl": "weak", "mpl": "weak", "apache": "permissive",
        "mit": "permissive", "bsd": "permissive", "isc": "permissive", "psf": "permissive",
        "cc0": "permissive"}
SKILL_GROUPS = ("opm.skill", "ovos.plugin.skill")


def license_text(dist) -> str:
    """The licence a package says it has: License-Expression (PEP 639), the
    classifiers, or a short License field (a whole licence text is skipped)."""
    meta = dist.metadata
    expr = meta.get("License-Expression")
    if expr:
        return expr
    classifiers = [c.split("::")[-1].strip() for c in meta.get_all("Classifier") or []
                   if c.startswith("License ::") and "OSI Approved" != c.split("::")[-1].strip()]
    if classifiers:
        return " / ".join(classifiers)
    short = (meta.get("License") or "").strip()
    return short if short and len(short) < 80 and "\n" not in short else ""


def family(text: str) -> str:
    low = (text or "").lower()
    for name, pattern in FAMILIES:
        if re.search(pattern, low):
            return name
    return "unknown" if not low else "other"


def tally(dists: Optional[Iterable] = None) -> Counter:
    """How many packages of each family are installed."""
    seen, out = set(), Counter()
    for dist in dists if dists is not None else metadata.distributions():
        name = (dist.metadata.get("Name") or "").lower()
        if not name or name in seen:
            continue
        seen.add(name)
        out[family(license_text(dist))] += 1
    return out


def skill_package(skill_id: str, dists: Optional[Iterable] = None):
    """(package name, licence text) for the package a skill came from, or None."""
    for dist in dists if dists is not None else metadata.distributions():
        for ep in dist.entry_points:
            if ep.group in SKILL_GROUPS and ep.name == skill_id:
                return dist.metadata.get("Name"), license_text(dist)
    return None
