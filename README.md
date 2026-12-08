# <img src='icon.png' card_color='#1E2735' width='50' height='50' style='vertical-align:bottom'/> Copyright Teacher

> **Concept** – an idea being tried out: built, but not yet used day to day.
> It may change a lot, or be dropped. Not in the Emkay store yet.

A patient teacher of copyright, licences and free software: who owns what you
make, "may I use it?", public domain, Creative Commons and gratis vs. free –
and every answer says where it applies. Made for [Emkay](https://emkay.ai),
works on any OpenVoiceOS.

It is built on [ovos-teacher-core](https://github.com/emkay-voice/ovos-teacher-core),
which does the teaching: the lesson (*I show you, we do one together, you
practise*), quick practice, the quiz, levels, reviews and learners.

This is the first part: level 2 (ages 10–13). Level 1 (6–9), the history of
free software and open source (14–18) and licence compatibility (adults) come
next.

## Examples

- "Teach me about copyright"
- "Let's practise may I"
- "May I use a CC BY-NC picture on t-shirts I sell?"
- "What is public domain?"
- "How long does copyright last?"
- "What is the difference between free and gratis?"
- "Copyright quiz"

In Danish: "Lær mig om ophavsret", "Lad os øve må jeg det", "Må jeg bruge et
CC BY-NC billede på t-shirts, jeg sælger?", "Hvor længe varer ophavsretten?"

## What it teaches

| Topic | What | From |
|---|---|---|
| Copyright | what you make is yours, it comes by itself, Google is not a licence | grade 4 |
| The Creative Commons marks | BY, SA, NC, ND – and CC0 | grade 4 |
| May I? | a work + a licence + something you want to do → yes or no, and why | grade 5 |
| Public domain | when a book becomes free – in your country | grade 5 |
| Gratis or free | a gratis game can be closed, free software can cost money | grade 5 |

**May I?** is worked out, not written out: a picture, a song, a photo, a
drawing or a story; a licence (all rights reserved, public domain, CC0 and the
six Creative Commons licences); and something to do with it (the class blog,
the football club's website, your own version, music in a video, t-shirts you
sell, a game you sell). The answer and the explanation follow from a table of
what each licence allows ([law/licenses.yaml](law/licenses.yaml)).

The board shows the licence as badges under the question – our own drawings,
one per mark.

## Where the answer applies

Copyright is national law, tied together by international agreements (the
Berne Convention) and, in Europe, by EU directives. So:

- The **country** comes from the assistant's location in `mycroft.conf`
  (`location.city.state.country.code`) – not from the language: someone who
  speaks English may live in Ireland, the USA or India.
- The **region** is found from the country: Denmark → the EU, Norway → the
  EEA, and the USA, the UK, Canada, Japan … each on its own
  ([law/places.yaml](law/places.yaml)).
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

Every rule in the two tables has a source – the licence's own legal text, the
EU directive, the country's law – and the date it was last checked against
it. Only the general rule is there (a known author's work: life + N years,
from the 1st of January after); films, anonymous works, government works and
the like have rules of their own. Laws change: the tables are dated so they
can be checked again.

## Settings

The control panel has the shared teacher page: learners and their progress
(also as a PDF), problems per lesson, explanations, writing on the screen,
time to think and "Answer questions". The country is the assistant's own
location.

## Languages

Danish and English. The texts are ordinary OpenVoiceOS locale files in
`locale/`, so the rest of Emkay's languages can follow through OVOS Localize.

## Category

**Education**

## Tags

#education #copyright #licenses #creativecommons #publicdomain #freesoftware #teacher #kids

## License

Apache-2.0. Made by [emkay-voice](https://github.com/emkay-voice), maintained by Andreas Lorensen.

The Creative Commons names and marks belong to Creative Commons; they are
named here only to teach what the licences mean. The badges on the board are
our own drawings.
