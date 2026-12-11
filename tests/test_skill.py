"""The skill on a fake bus: a lesson, answers to questions asked of the whole
assistant, and where the answers apply."""
import pytest
from ovos_utils.fakebus import FakeBus

from ovos_skill_copyright_teacher import CopyrightTeacherSkill, board
from ovos_skill_copyright_teacher.engines.may_i import MayI


@pytest.fixture
def skill(tmp_path):
    CopyrightTeacherSkill.__del__ = lambda self: None
    s = CopyrightTeacherSkill(bus=FakeBus(), skill_id="ovos-skill-copyright-teacher.test")
    s.settings["learners_file"] = str(tmp_path / "learners.json")
    s.initialize()
    s.said, s.answers = [], []
    s.speak = lambda text, *a, **k: s.said.append(text)
    s.say = lambda text, *a, **k: s.said.append(text)

    def get_response(dialog=None, *a, **k):
        s.said.append(dialog)
        return s.answers.pop(0) if s.answers else None
    s.get_response = get_response
    s.ask_yesno = lambda prompt, *a, **k: (s.said.append(prompt), s.answers.pop(0) if s.answers else None)[1]
    s.wait_for_answer = lambda: s.answers.pop(0) if s.answers else None
    s.gui = None
    yield s
    s.shutdown()


def at(monkeypatch, lang, country):
    monkeypatch.setattr(CopyrightTeacherSkill, "lang", property(lambda self: lang))
    monkeypatch.setattr(CopyrightTeacherSkill, "country", lambda self: country)


def ask(skill, question):
    out = skill.answer_question(question)
    return out.said if out else None


def test_may_i_in_danish_says_where(skill, monkeypatch):
    at(monkeypatch, "da-DK", "dk")
    a = ask(skill, "Må jeg bruge et CC BY-NC billede på t-shirts, jeg sælger?")
    assert a.startswith("Groft sagt: nej.")
    assert "i Danmark og resten af EU" in a and "ikke juridisk rådgivning" in a
    a = ask(skill, "må jeg bruge et cc by billede på min fodboldklubs hjemmeside")
    assert a.startswith("Groft sagt: ja.") and "hvem der har lavet det" in a


def test_may_i_in_english_where_unknown(skill, monkeypatch):
    at(monkeypatch, "en-US", "")
    a = ask(skill, "Can I use a CC BY-SA song in a video I put on YouTube?")
    assert a.startswith("In broad strokes: yes.") and "same licence" in a
    assert "I don't know where you live" in a


def test_how_long_by_country(skill, monkeypatch):
    at(monkeypatch, "en-US", "in")
    assert "In India" in ask(skill, "How long does copyright last?") and "60 years" in ask(skill, "how long does copyright last")
    at(monkeypatch, "da-DK", "no")
    assert "I Norge og resten af EØS" in ask(skill, "hvor længe varer ophavsretten")
    at(monkeypatch, "da-DK", "")
    assert "Jeg ved ikke, hvor du bor" in ask(skill, "hvor længe varer ophavsretten")


def test_other_questions_are_left_to_others(skill, monkeypatch):
    at(monkeypatch, "en-US", "us")
    assert ask(skill, "what is the weather like") is None
    assert ask(skill, "who wrote this book by the sea") is None
    assert "Apache" in ask(skill, "what license do you have")


def test_answers_in_a_lesson(skill, monkeypatch):
    at(monkeypatch, "da-DK", "dk")
    p = skill.engines["free_or_gratis"].generate("basic", 1)
    read = lambda said: skill.parse_answer(said, p, "da-DK")
    assert read("det er både gratis og fri") == "both"
    assert read("hverken gratis eller fri") == "neither"
    assert read("jeg tror det er gratis") == "gratis"
    bcs = skill.engines["borrow_copy_share"].generate("basic", 1)
    assert skill.parse_answer("det er at kopiere", bcs, "da-DK") == "copy"
    at(monkeypatch, "en-US", "us")
    assert skill.parse_answer("it is free of charge", p, "en-US") == "gratis"
    assert skill.parse_answer("free as in freedom", p, "en-US") == "free"
    assert skill.parse_answer("I think it's sharing", bcs, "en-US") == "share"
    marks = skill.engines["cc_marks"].generate("four", 1)
    assert skill.parse_answer("n c", marks, "en-US") == "nc"


def test_a_danish_lesson(skill, monkeypatch):
    from ovos_teacher_core.lesson import Lesson
    at(monkeypatch, "da-DK", "dk")
    skill.answers = ["jeg hedder Ida", "hun er elleve år"] + ["nej"] * 14
    learner = skill._learner()
    skill.run(Lesson(skill._teacher(), learner, "may_i"))
    t = " ".join(x for x in skill.said if isinstance(x, str))
    assert "Ida" in t and "Må du" in t and "resten af EU" in t


def test_the_board_draws_the_licence(skill):
    from ovos_skill_copyright_teacher import board
    svg = board.svg({"title": "CC BY-NC 4.0 ?", "lines": ["…"], "drawing": {"license": "by_nc"}})
    assert svg.count("<circle") >= 3 and ">BY<" in svg and ">NC<" in svg
    assert board.marks_of({"license": "all_rights"}) == ["copy"]
    term = {"title": "† 1955", "lines": [], "drawing": {"scene": "term", "died": 1955, "year": 2026, "term": 70}}
    assert "+70" not in board.svg({**term, "step": -1})      # not before the working has begun
    assert "+70" in board.svg({**term, "step": 0})


def test_may_i_problem_for_a_question():
    e = MayI()
    e.place = lambda: "us"
    p = e.problem("song", "by_nd", "video")
    assert p.answer == "no" and [s.key for s in p.steps][-1] == "where_license_country"


def test_level_3_questions(skill, monkeypatch):
    at(monkeypatch, "da-DK", "dk")
    assert "copyleft" in ask(skill, "hvad er gpl")
    assert "omdiskuteret" in ask(skill, "hvem er Richard Stallman")
    assert "pakker" in ask(skill, "hvad er du lavet af")


def test_the_inspector_names_the_last_skill(skill, monkeypatch):
    from ovos_bus_client.message import Message
    at(monkeypatch, "en-US", "us")
    skill.handle_inspect_last(Message("x"))
    assert "haven't seen" in skill.said[-1]
    skill.handle_skill_used(Message("mycroft.skill.handler.start", {}, {"skill_id": "ovos-skill-nowhere.test"}))
    skill.handle_inspect_last(Message("x"))
    assert "ovos-skill-nowhere" in skill.said[-1]


def test_compatibility_in_the_pipeline(skill, monkeypatch):
    at(monkeypatch, "en-US", "us")
    a = ask(skill, "May I use Apache 2.0 code in a GPL 2 only project?")
    assert a.startswith("No.") and "patent" in a and "not legal advice" in a
    assert ask(skill, "can I use LGPL code in a closed program").startswith("Yes")
    at(monkeypatch, "da-DK", "dk")
    assert ask(skill, "må jeg bruge mit billede i et lukket program") is None   # "mit" is "my" in Danish
    assert ask(skill, "må jeg bruge kode under mit licensen i et gpl 3 projekt").startswith("Ja.")
    assert "over nettet" in ask(skill, "hvad er agpl")


def test_the_country_is_teacher_cores_place(skill, monkeypatch):
    """mycroft.conf's location – and OpenVoiceOS' default (Lawrence, Kansas) is nobody's."""
    for loc, country in (({"city": {"name": "Helsingør", "state": {"code": "84", "country": {"code": "DK"}}}}, "dk"),
                         ({"city": {"name": "Lawrence", "state": {"code": "KS", "country": {"code": "US"}}}}, ""),
                         ({}, "")):
        monkeypatch.setattr(CopyrightTeacherSkill, "location", property(lambda self, loc=loc: loc))
        assert skill.country() == country, loc


def test_an_answer_has_its_marks_and_offers_practice(skill, monkeypatch):
    """teacher-core's Answer: a line per part, the licence's marks beside them, then_lesson on yes."""
    at(monkeypatch, "da-DK", "dk")
    a = skill.answer_question("Må jeg bruge et CC BY-NC billede på t-shirts, jeg sælger?")
    assert len(a.lines) > 2 and a.drawing["license"] == "by_nc" and a.then == "lesson"
    assert board.marks_of(a.drawing) == ["by", "nc"]
    started = []
    skill._learner = lambda *x, **k: {"name": "ida", "grade": "g5"}
    skill.run = lambda session: started.append(session.engine.id)
    skill.ask_yesno = lambda *x, **k: "yes"
    skill.show_board = lambda b: None
    skill.say_answer(a)
    assert started == ["may_i"]
