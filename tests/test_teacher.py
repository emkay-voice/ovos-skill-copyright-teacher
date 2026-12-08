"""The engines, the texts, the curriculum and the tables."""
import datetime
from pathlib import Path

import pytest

from ovos_teacher_core import curriculum
from ovos_teacher_core.testing import check_curriculum, check_dialogs, check_engine, check_locale

from ovos_skill_copyright_teacher import law
from ovos_skill_copyright_teacher.engines import ORDER, all_engines

ROOT = Path(__file__).resolve().parents[1]
LANGS = sorted(p.name for p in (ROOT / "locale").iterdir() if p.is_dir())
ENGINES = all_engines()
curriculum.load(str(ROOT / "curriculum"), ENGINES)   # the levels are in the YAML, as in the skill
PLACES = ["dk", "no", "us", "ca", "jp", "in", ""]     # the EU, the EEA, rules of their own, unknown


def placed(country):
    for e in ENGINES:
        e.place = lambda c=country: c
    return ENGINES


@pytest.mark.parametrize("country", PLACES)
@pytest.mark.parametrize("engine", ENGINES, ids=lambda e: e.id)
def test_engine(engine, country):
    placed(country)
    assert check_engine(engine) == []


@pytest.mark.parametrize("country", PLACES)
def test_texts(country):
    assert check_dialogs(placed(country), str(ROOT / "locale"), LANGS) == []


def test_locale():
    assert check_locale(str(ROOT / "locale"), LANGS) == []


def test_curriculum():
    assert check_curriculum(str(ROOT / "curriculum"), ENGINES) == []


def test_every_engine_is_taught():
    assert set(ORDER) == {e.id for e in ENGINES}


@pytest.mark.parametrize("lang", LANGS)
def test_the_same_files_in_every_language(lang):
    names = {p.name for p in (ROOT / "locale" / "en-US").iterdir()}
    assert {p.name for p in (ROOT / "locale" / lang).iterdir()} == names


# ---- the tables ----------------------------------------------------------------------

def test_every_rule_has_a_source_and_a_date():
    for name, rule in [*law.LICENSES.items(), *law.REGIONS.items()]:
        assert str(rule.get("source", "")).strip(), name
        assert isinstance(rule.get("checked"), datetime.date), name


def test_every_country_has_a_region_and_a_name():
    for code, region in law.COUNTRIES.items():
        assert region in law.REGIONS, code
        for lang in LANGS:
            names = (ROOT / "locale" / lang / "countries.value").read_text(encoding="utf-8")
            assert f"\n{code}," in "\n" + names, (lang, code)


def test_the_region_comes_from_mycroft_conf():
    conf = {"location": {"city": {"state": {"country": {"code": "DK", "name": "Denmark"}}}}}
    assert law.country_from_config(conf) == "dk"
    assert law.region_of("dk") == "eu" and law.where_kind("dk") == "eu"
    assert law.where_kind("no") == "eea"
    assert law.where_kind("us") == "country"
    assert law.country_from_config({}) == "" and law.where_kind("") == "unknown"
    assert law.where_kind("fo") == "unknown"       # not in the table: careful answers


# ---- may I? ----------------------------------------------------------------------------

@pytest.mark.parametrize("lic,action,allowed,why", [
    ("all_rights", "class_blog", False, ["ask_permission"]),
    ("public_domain", "sell_remix", True, ["public_domain"]),
    ("cc0", "tshirt", True, ["cc0"]),
    ("by", "tshirt", True, ["license_allows"]),
    ("by_nc", "club_site", True, ["license_allows"]),
    ("by_nc", "tshirt", False, ["not_commercial"]),
    ("by_nd", "tshirt", True, ["license_allows"]),
    ("by_nd", "remix", False, ["no_changes"]),
    ("by_nc_nd", "sell_remix", False, ["not_commercial", "no_changes"]),
    ("by_sa", "video", True, ["license_allows"]),
])
def test_may_i(lic, action, allowed, why):
    r = law.may_i(lic, action)
    assert (r.allowed, r.because) == (allowed, why)


def test_conditions():
    assert law.may_i("by_sa", "remix").conditions == ["credit", "share_alike"]
    assert law.may_i("by_sa", "class_blog").conditions == ["credit"]
    assert law.may_i("cc0", "remix").conditions == []


#: engines about words and ideas, not about a law: no "where"
NO_LAW = {"cc_marks", "free_or_gratis", "borrow_copy_share"}


def test_every_answer_says_where():
    for country in PLACES:
        for e in placed(country):
            for lvl in e.levels:
                for seed in range(20):
                    p = e.generate(lvl.id, seed)
                    keys = [s.key for s in p.steps]
                    if e.id not in NO_LAW:
                        assert any(k.startswith(("where_", "term_")) for k in keys), (e.id, keys)


# ---- how long? --------------------------------------------------------------------------

def test_free_from():
    assert law.free_from("eu", 1955) == 2026          # life + 70, from 1 January
    assert law.is_free("eu", 1955, 2026) and not law.is_free("eu", 1956, 2026)
    assert law.free_from("in", 1960) == 2021          # life + 60
    assert law.free_from("ca", 1960) == 2011          # free under the old rule, and it stayed free
    assert law.free_from("ca", 1975) == 2046
    assert law.free_from("us", 1990, published=1925) == 2021    # 95 years from publication
    assert law.free_from("us", 1990, published=1985) == 2061


def test_unknown_place_asks_only_what_holds_everywhere():
    placed("")
    e = next(e for e in ENGINES if e.id == "how_long")
    for seed in range(200):
        p = e.generate("near", seed)
        assert p.question == "how_long_unknown"
        assert law.free_everywhere(p.data["died"], p.data["year"]) is not None
