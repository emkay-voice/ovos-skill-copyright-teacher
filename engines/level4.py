"""Level 4 (practice, adults and developers): licence compatibility, AGPL,
LGPL and dual licensing, SPDX and NOTICE, changing a licence (CLA and DCO),
data and models, and copyright vs. trademark vs. patent.

Compatibility comes from the table in law/software.yaml.
"""
from ovos_teacher_core.engine import BOTH, CHOICE, VOICE, Param, Problem, Step

from .. import law
from .base import NO, YES, PlaceEngine

SOFTWARE = list(law.SOFTWARE)
PROJECTS = list(law.COMPAT["projects"])


class Compatibility(PlaceEngine):
    """May code under one licence go into a project under another?"""
    id = "compatibility"
    grade_from, grade_to = "g10", "g10"
    voice_fit = BOTH
    params = [Param("components", "list", SOFTWARE, choices=SOFTWARE),
              Param("projects", "list", PROJECTS, choices=PROJECTS)]
    levels = []   # curriculum/levels/compatibility.yaml

    def make(self, params, rng):
        return self.problem(rng.choice(params["components"]), rng.choice(params["projects"]))

    def problem(self, component: str, project: str) -> Problem:
        ok = law.compatible(component, project)
        data = {"component": component, "project": project, "where": self.country()}
        steps = [Step("sw_" + component, data), Step("compat_" + law.compat_reason(component, project), data),
                 self.where_step("software", self.country())]
        title = law.SOFTWARE[component]["written"] + (f" → {law.SOFTWARE[project]['written']}"
                                                     if project in law.SOFTWARE else "") + " ?"
        return Problem(question="compatibility", data=data, answer=YES if ok else NO, kind=CHOICE, choices=[YES, NO],
                       display=title,
                       drawing={"scene": "software", "licenses": [component], "project": project},
                       steps=steps, hints=[Step("hint_compat", data)])


class YesNoBank(PlaceEngine):
    """Yes-or-no questions by topic; each answer ends with where it applies."""
    voice_fit = VOICE
    grade_from, grade_to = "g10", "g10"
    #: id -> (right answer, topic)
    BANK = {}
    TOPICS = []
    SCOPE = "world"

    def make(self, params, rng):
        sid = rng.choice(sorted(k for k, (_, t) in self.BANK.items() if t in params["topics"]))
        key = f"{self.id}_{sid}"
        data = {"where": self.country()}
        return Problem(question=key, data=data, answer=self.BANK[sid][0], kind=CHOICE, choices=[YES, NO],
                       display="?", steps=[Step("why_" + key, data), self.where_step(self.SCOPE, self.country())])


class Practice(YesNoBank):
    """Running software over a network, libraries, dual licensing, SPDX and
    NOTICE – and changing a licence."""
    id = "practice"
    SCOPE = "software"
    BANK = {
        "agpl_server": (YES, "network"),       # AGPL code on your website: share the code with its users
        "gpl_server": (NO, "network"),         # GPL code only run on your own server: must share the code
        "lgpl_link": (YES, "network"),         # a closed program may use an LGPL library, replaceable
        "dual": (YES, "network"),              # the author may offer the same code under two licences
        "spdx_id": (YES, "files"),             # "Apache-2.0" is an SPDX identifier
        "notice_file": (YES, "files"),         # with Apache-2.0 code you pass on its NOTICE file
        "license_file": (YES, "files"),        # a project should have a LICENSE file
        "no_licence_free": (NO, "files"),      # code on GitHub with no licence is free to use
        "relicense_alone": (NO, "relicense"),  # you alone may change the licence of a project many wrote
        "relicense_all": (YES, "relicense"),   # without a CLA: everyone who wrote code says yes, or their code goes
        "cla": (YES, "relicense"),             # a CLA gives the project rights to the contributions
        "dco": (NO, "relicense"),              # a DCO gives the project the right to change the licence
        "emkay_asked": (YES, "relicense"),     # Emkay asked those who wrote the code before changing licence
    }
    params = [Param("topics", "list", ["network", "files", "relicense"], choices=["network", "files", "relicense"])]
    levels = []   # curriculum/levels/practice.yaml


class DataModels(YesNoBank):
    """Data and models, moral rights, software patents – and the people
    behind the movements."""
    id = "data_models"
    BANK = {
        "data_apart": (YES, "data"),           # Emkay keeps CC BY-SA data out of the Apache code
        "data_licence": (YES, "data"),         # a dataset can have a licence of its own
        "open_weights": (NO, "data"),          # open weights alone make an open source AI
        "osaid": (YES, "data"),                # OSI published a definition of open source AI in 2024
        "weights_settled": (NO, "data"),       # everyone agrees whether model weights are protected
        "moral_eu": (YES, "rights"),           # in Europe the right to be named stays, even after selling the rights
        "moral_us": (NO, "rights"),            # moral rights are as strong in the USA as in Europe for all works
        "sw_patents": (YES, "rights"),         # software patents are treated differently in the USA and Europe
        "people_debated": (YES, "rights"),     # key people of the movements, Stallman included, are debated
    }
    params = [Param("topics", "list", ["data", "rights"], choices=["data", "rights"])]
    levels = []   # curriculum/levels/data_models.yaml


class IPKind(PlaceEngine):
    """Copyright, trademark or patent – three different things."""
    id = "ip_kind"
    grade_from, grade_to = "g9", "g10"
    voice_fit = VOICE
    KINDS = ["copyright", "trademark", "patent"]
    BANK = {"product_name": "trademark", "logo": "trademark", "slogan": "trademark",
            "code": "copyright", "song": "copyright", "manual": "copyright",
            "invention": "patent", "machine_method": "patent"}
    params = []
    levels = []   # curriculum/levels/ip_kind.yaml

    def make(self, params, rng):
        sid = rng.choice(sorted(self.BANK))
        kind = self.BANK[sid]
        data = {"ip_case": sid, "choices": list(self.KINDS), "where": self.country()}
        return Problem(question="ip_kind", data=data, answer=kind, kind=CHOICE, choices=list(self.KINDS),
                       display="© · ™ · ⚙", steps=[Step("why_ip_" + sid, data), Step("ip_" + kind, data),
                                                  self.where_step("ip", self.country())],
                       hints=[Step("hint_ip", data)])
