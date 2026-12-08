"""What the engines share: where the assistant is, and which year it is.

An engine knows no language, but the answers depend on the place – copyright
is national law. The skill tells the engines where it is (``place``, a
country code from mycroft.conf, "" when unknown) and the year; tests set
them directly.
"""
import datetime

from ovos_teacher_core.engine import Engine, Step

from .. import law

YES, NO = "yes", "no"


class PlaceEngine(Engine):
    #: the country the answers are for: a callable giving a code, "" when unknown
    place = staticmethod(lambda: "")
    #: this year (copyright runs out on 1 January)
    year = staticmethod(lambda: datetime.date.today().year)

    def country(self) -> str:
        return (self.place() or "").lower()

    def where_step(self, scope: str, country: str) -> Step:
        """The step that says where the answer applies. ``scope`` is
        "license" (a licence reads the same everywhere), "law" (the country's
        own law), "term" (when a work becomes free depends on the country) or "berne" (nearly everywhere, through the Berne
        Convention)."""
        return Step(f"where_{scope}_{law.where_kind(country)}", {"where": country})
