# Style D in one page

The full method, with the reason behind every rule, is `long-film.md`. Paths here are from the skill folder.

## Style D: a long film (1–3 minutes, one SVG page, rendered to MP4)

A promo or explainer *film*: 10–20 shots, silent, a caption per shot, delivered as an MP4. The full method, with
the reason behind every rule, is `references/long-film.md`; the positive example is `examples/loop-promo/film.html`
(a 2-minute promo, read its source). In one paragraph each:

1. **Story before look.** One hero object travels through one world; the process steps are places in it, not slides.
   Hard cuts between shots, the camera moves inside them. A fixed step rail with one panel per step read as "an
   animated slide deck"; the same content as one card riding one loop "tells the story more clearly".
2. **One idea, one shape, the same shape every time it recurs**, picked from what the idea does (flows into one
   place, builds up, gets sorted, is handed over, crosses a threshold) in a world that fits the subject. In the
   worked example a list is printed tape, a score is a dial and feedback is a sticky note; those are one film's
   choices, not a menu. For a data story, find the one sentence and the numbers that carry it first, and draw every
   number in proportion (step 1b). A first cut drawn as rounded boxes with text was sent back as
   "too card based"; redrawing each idea as its own object fixed it without changing a word.
3. **Words in one place, per cut** (`STR.public`, `STR.internal`, chosen by `?v=`). For a cut with a real client's
   lines: verbatim, attributed and dated, an AI agent's words labelled as the agent's, your framing outside the quote
   marks, invented figures labelled "example", a small tag per shot naming the run it came from.
4. **Fact-check every real line, and whether each shot shows something that happened, BEFORE the first full render.**
   True quotes did not make a true picture: 118 of 118 quotes were real and six shots still overclaimed.
5. **Contact sheet of every shot in every cut**, then **durations from the words actually drawn**
   (`film_beats.js` → `fit_durs.py` → `pace_check.py`), then render, gate, deliver.
6. **Before building, three directions on the same two shots** (step 0 of `references/long-film.md`; skip it when the
   look is already chosen); **after rendering and before delivering, reviewers chosen by who appears in the film**
   (step 9): a cold viewer and a fact checker always, plus a stand-in for any colleague whose work is
   shown and for any client who is named, all from one review pack (every on-screen string as built, the sources,
   frames pulled from the final MP4). On a data film the cold viewer and fact checker found nothing that had to
   change, and the two stand-ins found five things. A film about someone's data shown in public has its own rules
   (no actor in a challenge, copies "on purpose", no open question on screen, the client's hope in the client's own
   words, names only by the owner's choice): see `references/long-film.md`.

```sh
python3 <skill>/scripts/style-d/new_film.py my-film            # kit.js, fonts/, a plumbing-only film.html
cd my-film
uv run --with playwright --with pillow python <skill>/scripts/style-d/render.py film.html --per-shot --out sheet-public
#   -> sheet-public.png (one still per shot) + a list of labels the frame cuts; look at both, for every cut
node <skill>/scripts/style-d/film_beats.js film.html             # beats.<cut>.json from what is drawn, + advisories
python3 <skill>/scripts/style-d/fit_durs.py beats.public.json    # paste into DURS, then pace_check.py: ALL OK
uv run --with playwright python <skill>/scripts/style-d/render.py film.html --video film.mp4 --variant public
python3 <skill>/scripts/style-d/film_player.py film.mp4 steps.json --out film-player.html   # only when the film goes in a deck or page
```

**In a deck or a page, put the film in the player, not a bare `<video>`.** Hover or drag on its progress bar and a picture
of that step appears above the pointer with its time and name, so the viewer sees where they will land before letting go;
beside it, a picture list of the steps to jump from. `references/long-film.md`, "A film people can search".

## The traps met most

- Style D: a fact-check that arrives after rendering throws the render away (twice in the worked example); a font
  that is not bundled renders silently in a fallback (`render.py` now stops instead); a camera pan at the end of a
  shot crops the labels on the far side, so check the END still of every shot. A wiped-in caption shows half a
  sentence on any still (`setupFilm({capMode:'fade'})`); a count-up caught mid-shot reads as the result (hold the
  final counts ≥ 2 s); picture text under 26 px was called too small for a room. In a data film, a caption true of
  the data but false of the picture on screen (a rider "finds no bike" beside parked bikes), and drawn things that do
  not add up across shots (40 bikes leaving for 16 free docks), are what a cold viewer finds first: write the sums
  into the film as a self-check that throws.
