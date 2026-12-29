# <img src='https://raw.githubusercontent.com/emkay-voice/ovos-skill-copyright-teacher/main/icon.png' card_color='#1E2735' width='50' height='50' style='vertical-align:bottom'/> Copyright Teacher

> **Alpha** – built and being tried out, not yet used day to day. It may
> still change a lot.

> **Not reviewed by professionals** – none of the texts have been read through
> by teachers or other professionals yet. Corrections are very welcome as an issue.

A patient teacher of copyright, licences and free software: who owns what you
make, "may I use it?", public domain, Creative Commons and gratis vs. free –
and every answer says where it applies. Made for [Emkay](https://emkay.ai),
works on any OpenVoiceOS.

It is built on [ovos-teacher-core](https://github.com/emkay-voice/ovos-teacher-core),
which does the teaching: the lesson (*I show you, we do one together, you
practise*), quick practice, the quiz, levels, reviews and learners.

Levels, as in the plan: level 1 "who owns a drawing?" (ages 6–9), level 2
"may I use it?" (10–13), level 3 "free software and open source" (14–18) and
level 4, practice for adults and developers. The shared grade ladder ends at
grade 10, so level 4 sits at the top of it.

## Examples

- "Teach me about copyright"
- "Let's practise may I"
- "May I use a CC BY-NC picture on t-shirts I sell?"
- "What is public domain?"
- "How long does copyright last?"
- "What is the difference between free and gratis?"
- "Copyright quiz"
- "What are you made of?"
- "What is copyleft?"
- "May I use Apache 2.0 code in a GPL 2 only project?"

In Danish: "Lær mig om ophavsret", "Lad os øve må jeg det", "Må jeg bruge et
CC BY-NC billede på t-shirts, jeg sælger?", "Hvor længe varer ophavsretten?"

## What it teaches

| Topic | What | From |
|---|---|---|
| Who owns it? | what you make is yours; ask first and say who made it | the year before grade 1 |
| Borrowing, copying or sharing | the book goes back, there are more of it, or others see it | grade 1 |
| Copyright | what you make is yours, it comes by itself, Google is not a licence | grade 4 |
| The Creative Commons marks | BY, SA, NC, ND – and CC0 | grade 4 |
| May I? | a work + a licence + something you want to do → yes or no, and why | grade 5 |
| Public domain | when a book becomes free – in your country | grade 5 |
| Gratis or free | a gratis game can be closed, free software can cost money | grade 5 |
| The four freedoms | run, study and change, share copies, share your improvements | grade 8 |
| Copyleft or permissive | GPL, LGPL, MPL, AGPL, MIT, BSD, Apache – and may a company put it in a closed program? | grade 8 |
| From GNU to today | what came first: GNU, the FSF, the GPL, Linux, open source, Creative Commons … Mycroft | grade 8 |
| Where in the world? | the same book in another country – free there, but not here? | grade 9 |
| Copyright in the world | Berne, fair use vs. the EU's exceptions, and AI – presented neutrally | grade 9 |
| Copyright, trademark or patent | three different things | grade 9 |
| Compatibility | may code under one licence go into a project under another – or a closed program? | level 4 |
| Licences in practice | AGPL and networks, LGPL and libraries, dual licensing, SPDX, LICENSE and NOTICE, changing a licence (CLA vs. DCO) | level 4 |
| Data and models | data licences, open weights vs. open source AI, moral rights, software patents, the people behind | level 4 |

**May I?** is worked out, not written out: a picture, a song, a photo, a
drawing or a story; a licence (all rights reserved, public domain, CC0 and the
six Creative Commons licences); and something to do with it (the class blog,
the football club's website, your own version, music in a video, t-shirts you
sell, a game you sell). The answer and the explanation follow from a table of
what each licence allows ([law/licenses.yaml](https://github.com/emkay-voice/ovos-skill-copyright-teacher/blob/main/law/licenses.yaml)).

## The board

Everything said is also written on the board, and under it there is a
picture – our own drawings in Emkay's colours, with no photos and no faces:

- the licence as badges, one per mark (a person for BY, two arrows going
  round for SA, a coin crossed out for NC, an equals sign for ND, a zero for
  CC0, © and © crossed out), with the work in front of them
- a child, an arrow and the work, for "who made it?"
- a book going back, two sheets alike and one drawing to many, for borrowing,
  copying and sharing
- a ruler from the year the author died (+50, +60, +70, +100) with your
  country's term lit up and this year marked – shown once the working has
  begun, so it doesn't give the answer away

## What is Emkay made of?

The licence inspector reads the licences of the packages the assistant runs –
from their installed metadata, nothing is fetched – and shows the families as
bars on the screen:

- "What are you made of?" – "I am made of 53 packages of code. The biggest
  families are 23 MIT, 19 Apache …"
- "Which licence does the skill you just used have?" – the package behind the
  last skill that answered, and its licence

Free software and open source are presented with both movements' own
reasons; Richard Stallman is described by what he did, and as a central and
also a debated figure.

## Where the answer applies

Copyright is national law, tied together by international agreements (the
Berne Convention) and, in Europe, by EU directives. So:

- The **country** comes from the assistant's location in `mycroft.conf`
  (`location.city.state.country.code`) – not from the language: someone who
  speaks English may live in Ireland, the USA or India. OpenVoiceOS' default
  location (Lawrence, Kansas) counts as not set: nobody chose it.
- The **region** is found from the country: Denmark → the EU, Norway → the
  EEA, and the USA, the UK, Canada, Japan … each on its own
  ([law/places.yaml](https://github.com/emkay-voice/ovos-skill-copyright-teacher/blob/main/law/places.yaml)).
- **Every answer says where it holds**: "in Denmark and the rest of the EU",
  "in the USA". Creative Commons licences read the same everywhere; how long
  copyright lasts doesn't.
- When the country isn't set, or isn't in the table, the teacher says so and
  answers from what holds nearly everywhere – "it may be different where you
  live". "How long?" then only asks about books that are free (or protected)
  everywhere.

**The law is explained in broad strokes, never as legal advice.** Answers to
questions asked of the assistant say so.

## Where the rules come from

Every rule in the tables – licences, countries, software licences and their
compatibility ([law/software.yaml](https://github.com/emkay-voice/ovos-skill-copyright-teacher/blob/main/law/software.yaml)), and the history
([law/history.yaml](https://github.com/emkay-voice/ovos-skill-copyright-teacher/blob/main/law/history.yaml)) – has a source – the licence's own legal text, the
EU directive, the country's law – and the date it was last checked against
it. Only the general rule is there (a known author's work: life + N years,
from the 1st of January after); films, anonymous works, government works and
the like have rules of their own. Laws change: the tables are dated so they
can be checked again.

## For teachers and parents

[A guide for teachers and parents](https://github.com/emkay-voice/ovos-skill-copyright-teacher/blob/main/docs/guide/README.md) – every topic and
level, a lesson as it goes with the boards, the curriculum map, the questions
it answers, and the sources of every rule – also as a
[PDF](https://github.com/emkay-voice/ovos-skill-copyright-teacher/blob/main/docs/guide/emkay-copyright-teacher-guide.pdf). Most of it is made from
the teacher itself by `tools/make_guide.py`, so it says what the teacher
really does.

## Safe and calm

Like every Emkay teacher, it is built on
[ovos-teacher-core](https://github.com/emkay-voice/ovos-teacher-core), and so
it has teacher-core's **safety layer**, which can't be turned off. If someone
tells something serious – someone hurts them, they are afraid at home, they
are being bullied, they want to hurt themselves – in the middle of a lesson
too, the teacher answers calmly and kindly, never asks about it and never
promises to keep it a secret, points to a grown-up they feel safe with,
gives the country's children's helpline and the emergency
number, and stops. Nothing about it is kept – not even where parents can see
the progress. The texts are not yet reviewed by people who work with
children. A grown-up who tells something gets the same answer for now; an
answer and a helpline for grown-ups is coming ([ovos-teacher-core#41](https://github.com/emkay-voice/ovos-teacher-core/issues/41)).
See [teacher-core's docs/safety.md](https://github.com/emkay-voice/ovos-teacher-core/blob/main/docs/safety.md).

A grown-up in the home can turn on **calm mode** per learner in the control panel – short
sentences, the same words each time, the plan said first, more time to answer
– and **"I need a break"** works for everyone. See
[teacher-core's docs/calm.md](https://github.com/emkay-voice/ovos-teacher-core/blob/main/docs/calm.md).

## Settings

The control panel has the shared teacher page: learners and their progress
(also as a PDF), problems per lesson, explanations, writing on the screen,
time to think and "Answer questions". The country is the assistant's own
location.

## Without the control panel

The settings are in `~/.config/mycroft/skills/ovos-skill-copyright-teacher.emkay-voice/settings.json`:

| Setting | Default | What it does |
|---|---|---|
| `practice_count` | `6` | Questions or problems per lesson, 3–20 |
| `explain` | `"normal"` | `"normal"`: a level the learner already knows starts with one done together. `"short"`: straight to practice |
| `answer_seconds` | `60` | How long the teacher waits for an answer before asking again, 20–300 seconds |
| `answer_questions` | `true` | Answer questions about the subject when they're asked of the assistant, before Wikipedia and others, and offer to show more |
| `show_board` | `true` | Write on the screen while the teacher talks |
| `demo_pause` | `2` | "Show me all the examples": the pause between them, in seconds |
| `learners_file` | not set | Another file for the learners and their progress than the one all the teachers share |

For example, shorter lessons, and more time to think:

```json
{
  "practice_count": 4,
  "answer_seconds": 120
}
```

OpenVoiceOS makes the file the first time the skill runs: add your lines inside its `{ }` and keep
the rest. Changes work from the next lesson; restart OpenVoiceOS after changing `learners_file`.

## Languages

All 14 of Emkay's languages: Danish and English, written by hand, and
Basque, Brazilian and European Portuguese, Catalan, Dutch, French, Galician,
German, Italian, Norwegian, Spanish and Swedish, which are machine-translated
and only lightly checked. Corrections are very welcome – the texts are
ordinary OpenVoiceOS locale files in `locale/`, so they can be fixed there or
through OVOS Localize.

The translated locales are generated from `tools/translations/<lang>.py` by
`python tools/translations.py <lang>`. It checks that every file English has
is there, with the same fields, and builds the `write_*` screen texts, the
country names, `skill.json` and the control-panel texts.

## Category

**Education**

## Tags

#education #copyright #licenses #creativecommons #publicdomain #freesoftware #teacher #family

## Questions and ideas

Ask, share an idea or show what you made in [Teachers](https://github.com/orgs/emkay-voice/discussions/categories/teachers) in Emkay's discussions – reading needs no account. Something that doesn't work goes in this repo's [issues](https://github.com/emkay-voice/ovos-skill-copyright-teacher/issues).

## License

Apache-2.0. Made by [emkay-voice](https://github.com/emkay-voice), maintained by Andreas Lorensen.

The Creative Commons names and marks belong to Creative Commons; they are
named here only to teach what the licences mean. The badges on the board are
our own drawings.
