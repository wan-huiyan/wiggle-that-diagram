---
name: wiggle-that-diagram
description: "Use when someone asks to animate an illustration in an HTML slide deck or HTML report, show how a mechanism, workflow or data flow works step by step, make an explainer animation for a slide, slow an animation down because it is too fast to read, add captions to one, check a captioned animation's reading time, or offer three animation styles to pick from. By default builds one captioned loop as one HTML file (live SVG), with one agent. On request: a diagram-clip or whiteboard style (huashu-art-motion), or style D, a 1-3 minute silent promo or explainer film rendered to MP4. Use for \"make a promo video\", \"an explainer film\", \"a video for the team\"."
metadata:
  author: "Huiyan Wan, built with Claude (Anthropic)"
  license: "MIT"
  version: "1.9.0"
  created: "2026-11-05"
  base_skill: "huashu-art-motion 1.2.0"
---

# wiggle-that-diagram: a diagram that explains itself

Turn one static "how it works" diagram into a short, captioned, looping animation in one HTML file, for a slide
deck or a report. Every step stays on screen long enough to read, and a check fails if one does not.

**The default is one live-SVG loop (style C), built by you.** No extra agents, no video tools. `<skill>` below is
this skill's folder.

| Asked for | Read |
|---|---|
| nothing special: "animate this diagram" | carry on below |
| three styles to pick from, a whiteboard or diagram-clip style, or all of them in one slide with a switcher | `references/three-styles.md` |
| a film: a 1–3 minute silent promo or explainer with words on screen, as MP4 (style D) | `references/long-film-overview.md`, then `references/long-film.md` |
| only "is this animation readable?" | "Check the reading time" below |

## When to use it, and when not

Use it when:
- a deck or HTML report has a mechanism diagram (files flow, rules check, a person approves) and the reader
  should *see it happen*, step by step, with words they can read;
- the user wants options in genuinely different formats, not three colour schemes of one;
- an earlier animation was "too fast to read" or needs captions.

- someone wants a 1–3 minute silent promo or explainer film with words on screen (style D).

Do not use it for: a single micro-interaction (use `animate`), a narrated video with voice-over (use
`huashu-art-motion` directly), or a chart of numbers (use `dataviz`).

## Make the loop

`examples/library-hold/` is one diagram taken through these steps by one agent: the input (`diagram.svg`), the
captions (`beats.json`) and the film's two source files (`style-c/`). Start from it, or from `examples/pizza/`.

1. **Find the mechanism and one concrete example.** Read the host page (read only). Pick the moment to show and ONE
   real example threaded through every step (one row, one record, one case, with its real values). List what must
   not be invented (ids, figures, imagery). → Check: you can say each step as "this object does this", with a noun
   and a verb.
2. **Write the captions first.** One sentence per step, 3–6 steps, in `beats.json` (format:
   `scripts/common/beats.example.json`). Then run the reading check:
   ```sh
   python3 <skill>/scripts/common/pace_check.py beats.json
   ```
   → Check: every step OK, and the user has agreed the loop length it gives (or shorter captions).
3. **Draw.** `src/<film>.svg` is one `<svg id="scene" class="scene">` holding `<g id="world">`; tag every `<text>`
   or its group with `data-b="<step>"`, 1-based, the step in which the camera FIRST shows it. `src/<film>.js` holds
   the camera frames `FR` / `ORDER` (each with a `w` rect for wide screens and a `t` rect for narrow ones), reveals
   with `R(selector, step, offset)`, moves with `camTo(i, step, offset)` and line draws with `draw()`. In the JS the
   step is **0-based** (`B[0]` is step 1). `R()` is only for words, at offset ≥ 2.5 s; shapes and words that arrive
   with the caption use `tl.to(…, T(step, offset))`. Wrap any element that has its own `transform` in a parent `<g>`
   and animate the child. To match the host page, put new `:root` tokens (`--panel`, `--ink`, `--line`, `--gold`,
   `--cap-ink`, …) in a theme file.
4. **Build.**
   ```sh
   python3 <skill>/scripts/style-c/build.py beats.json --src src --out final [--css theme.css]
   ```
   The page loads GSAP and the Outfit font from the web. **If it has to open with no network** (a client meeting,
   a locked-down laptop), add `--gsap <path to gsap.min.js>`: the library and the font then sit inside the file
   (about 230 KB instead of 20). This skill does not ship GSAP, which has its own licence; get version 3.12.5 with
   `npm pack gsap@3.12.5`, then `tar -xzf gsap-3.12.5.tgz` (the file is `package/dist/gsap.min.js`); ask the user
   before you download it.
5. **Check before showing anyone** (needs Google Chrome):
   ```sh
   uv run --with playwright python <skill>/scripts/style-c/test_contract.py final/<film>.html --stills stills
   uv run --with playwright python <skill>/scripts/style-c/widthcheck.py final/<film>.html
   uv run --with playwright python <skill>/scripts/style-c/offline_check.py final/<film>.html   # only with --gsap
   ```
   Then look at every still at both widths: no word cut by the frame, nothing drawn over a word. Test inside the
   real host page (parent side of `references/embed-contract.md`).
6. **Hand over** the file, its loop length, what was invented on the picture (for the user to confirm) and what was
   not checked. For a picture of it in a README or chat: `scripts/style-c/gif.py`.

## Check the reading time of any captioned animation

No build needed, and it does not matter what made the animation. Give it the subtitles:
```sh
python3 <skill>/scripts/common/pace_check.py captions.vtt     # or captions.srt
```
It fails every step shorter than `max(4.5 s, words / 3 + 1.5 s)` and prints the shortest running time the captions
allow. It reads only the captions, so words drawn in the picture are not counted. It counts space-separated words
and refuses Chinese, Japanese and Thai.

## Pacing (the user's main complaint about the first cut)

The first prototypes were 8–13 s. The reader's verdict: too fast to read what was happening, and it needed captions. The rule used for the rebuild:
- each beat lasts ≥ max(4.5 s, (caption words + new picture words) / 3 + 1.5 s). The canonical count is
  `scripts/common/pace_check.py` (and style C's `build.py`, which counts the same way from the SVG). Style A's own
  `pace_check.py` checks the built film's real label times and differs in one way: a word repeated by a new label
  in a later beat counts again there;
- something new appears only ≥ 2.5 s after the previous words; the camera holds still while words are read;
- slow camera moves between beats (1.4–2.0 s, sine easing), at most ONE quick accent per film, on the verdict;
- ≥ 1 s hold on the last frame before the loop.

Consequence to tell the user up front: captions of ~20 words per beat make 5–6 beat films of 40–80 s. In the
worked example the brief's 18–34 s targets were impossible (captions alone needed 31.5–51.7 s); all three
agents chose the reading rule and built 35–82 s loops, which nobody had confirmed with the user. Shorter loops
mean shorter captions, changed once in `beats.json` for all styles.

Count the picture words from what is drawn, not from a list kept by hand. On the style D film a hand list drifted
four times and every drift was a pacing failure found late; `style-d/film_beats.js` reads the rendered SVG instead,
and on its first run it found five shots 0.2–1.2 s short that the hand list had passed.

## Embed contract, size and phones (summary; full text in `references/embed-contract.md`)

- One HTML file per film, loaded by the host into `<iframe srcdoc>`. Picture + caption strip +
  step rail + Play/Pause, nothing else. Media base64-inline; only Google Fonts and pinned GSAP may load.
- Posts `{type:'anim-height', h}` (h = root element height, so it can shrink); starts paused on beat 1's
  finished frame; `anim-play` / `anim-pause` messages; autoplays only when opened on its own.
- Forwards wheel, navigation keys and swipes to the deck as `deck-wheel` / `deck-key` / `deck-swipe` with the
  verbatim snippet, so one gesture still moves one slide.
- Reduced motion: never autoplay, show the verdict frame and every caption as a numbered list, rail still jumps.
- Budgets: video styles ≤ 900 KB per file (A rendered at 960×540, B at 720×720 / 24 fps); SVG style ≤ 40 KB of the
  film's own code (with `--gsap` the library and font come on top).
- Phones: captions ≥ 16 px at a 360 px iframe, unclipped, height stable across beats. Text on the picture came
  out at 10–14 px at 360 px in every style, so keep picture text to short labels and let the caption explain.

## Known traps (live SVG; all traps with fixes in `references/traps.md`)

- Style C: fit camera frames to the aspect before interpolating; use sine, not power2; wrap translated SVG
  elements before GSAP animates them.

## Scripts

Every script starts with a one-line comment saying what it does and its inputs. The full table, and what has and has
not been run, is in `references/scripts.md`. The style C set: `style-c/build.py` (`--css`, `--gsap`),
`test_contract.py`, `widthcheck.py`, `offline_check.py`, `camdbg.py`, `gif.py`; `common/pace_check.py`.

Dependencies for the default path: Python 3. The browser checks and `gif.py` also need `uv`, Google Chrome and
(for GIFs) ffmpeg.

## Credits

- **[huashu-art-motion](https://github.com/alchaincyf/huashu-art-motion)** by 花叔 (alchaincyf), MIT licence: the
  direction method (shot lists, camera grammar, the ways an explainer fails, film_gate and storyboard_lint) and
  the rendering engine for styles A and B (t1_3b1b and y3_whiteboard grammars). This skill's style A and B
  scripts are written to run inside a copy of that engine. Its licence notice is in `THIRD_PARTY_NOTICES.md`.
- **[GSAP](https://gsap.com)** (GreenSock, now part of Webflow), under its own
  [standard licence](https://gsap.com/standard-license). Style C loads it from cdnjs, or puts the user's own copy in the
  page with `--gsap`; it is not shipped with this skill.
- **Fonts:** [Outfit](https://fonts.google.com/specimen/Outfit) and [Kalam](https://fonts.google.com/specimen/Kalam)
  (SIL Open Font License) load at runtime for styles A–C; Outfit is bundled for style D in
  `scripts/style-d/fonts/` with its licence, so a film never renders in a fallback font.
- **Made by** Huiyan Wan with **Claude** (Anthropic), in Claude Code: Claude ran the build as parallel agents (one per
  style, plus independent reviewers) and wrote this skill from what worked and what broke.

## Changelog

- **1.9.0** (2026-12): the default is now one live-SVG loop built by one agent; the other styles, the long film and
  the multi-agent briefs moved to `references/`. `pace_check.py` reads `.srt` and `.vtt`, so it can check any captioned
  animation. `build.py --gsap` makes a page that opens with no network. `gif.py` can film a whole loop. New example:
  `examples/library-hold/`.
- **1.8.0** (2026-12-17): a player for a finished film (`film_player.py`): a picture of the step appears while you hover
  or drag on the progress bar, plus a picture list of steps. Taken from a film of over three minutes inside a client deck. Also
  three traps for `long-film.md` (an ending that states the problem, model numbers drawn like real people, keyframes
  for a film with a seek bar), and `data-texture="1"` in `film_beats.js` for text that is a texture, not words to read.
- **1.7.0** (2026-11-26): lessons from building the two README demo films (five review rounds each). Step 1b gains
  two checks: every caption is true of the picture while it shows, and the things the film moves add up across shots,
  enforced by a self-check in the film. Claim only what the numbers measure, give a headline figure one comparison,
  and change the example data rather than the wording when the picture is false. A poster frame for README or slide
  thumbnails (step 8). Four traps: a counter showing a value before anything lands, an ending that repeats an earlier
  frame, a label in the row of figures, text size assumed instead of measured. Two demo films in the README.
- **1.6.0** (2026-11-25): makes style D generic for data stories, after a cold test on two new subjects. Shapes are
  picked by what the idea does (a new table), and the two films' choices are labelled examples, not a menu. A new
  step 1b: one sentence with one claim, at most three numbers that each quote it, charts built from the world's own
  objects (new kit helper `units()`), honest proportions. The hero must act in every shot it is in. One shape per
  kind of quantity. The palette is swappable (`window.KIT_THEME`, now also setting the page background; light-ground
  keys documented). `film_beats.js` now counts each number left on screen as its own word (two side by side were
  one). Safe area under a camera push, mid-shot stills for motion shots, and a rule that a cold-test subject must
  not be named in the skill.
- **1.5.0** (2026-11-25): lessons from a second style D build, a short film about a client's data for an internal
  audience. `long-film.md` gains step 0 (three directions on the same two shots), reviewers chosen by who appears in
  the film (step 9, with a frame-pull script), a section on showing someone's data in public, six data-story shapes
  to draw (no new kit functions), a 26 px floor for stage labels and five traps. The film skeleton now starts with
  `capMode:'fade'`. `kit.js`: `setupFilm({capMode:'fade'})` fades captions in whole. `render.py` asks for both Outfit
  weights before its font check, so a film whose first frame has no text no longer fails it (a missing font file
  still stops the run with the same message).
- **1.4.0** (2026-11-25): style D, a 1–3 minute silent film rendered to MP4 from one SVG page. Adds the shape kit
  (`kit.js`: tape, dial, sticky note, waveform, dot figure, bulb, lens, balance, lamp, ring track, robot, the hero
  card), the renderer that stops on a missing font, a word count from the drawn SVG (`film_beats.js`) and
  `fit_durs.py`, the bundled Outfit font, the `loop-promo` example, and `references/long-film.md` with the method and
  every lesson from three versions of a real promo: story before look, one idea one shape, real-line rules, fact-check
  before rendering, contact sheets of every cut. `render.py --per-shot` makes the sheet and lists labels cut by the
  frame. Tested cold by a fresh agent on a new topic; its findings are folded into the guide.
- Versions 1.0–1.3 (5–6 Nov 2026) kept no changelog; the "Worked example" and "Scripts" sections record what they shipped.
