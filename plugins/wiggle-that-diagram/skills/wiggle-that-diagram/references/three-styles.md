# Three styles to pick from (A diagram clip, B whiteboard, C live SVG)

Read this when the user asks for options, for styles A or B, or for all of them in one slide. The default path
(one style C loop, one agent) is in `SKILL.md`. Paths here are from the skill folder.

Styles A and B need the `huashu-art-motion` skill (its engine), `uv`, Google Chrome and ffmpeg.

## The three styles (they differ in format, not palette)

| | A · diagram clip | B · whiteboard | C · live SVG |
|---|---|---|---|
| Picture | huashu engine canvas scene, t1_3b1b grammar, rendered to a text-free H.264 | huashu y3_whiteboard grammar, dark board, pen draws and hand-letters (Kalam), square video | Inline SVG world filmed by a virtual camera (viewBox tweened by GSAP 3.12.5) |
| Words on the picture | HTML labels placed over the video from a dumped camera track (always sharp) | Drawn into the video (must be big enough for a phone) | Real SVG text (sharp, reflows by changing camera frames per width) |
| Size per film (worked example) | 360–820 KB (budget 900 KB) | 847–886 KB (budget 900 KB) | 21–34 KB (budget 40 KB) |
| Feels like | a clean 3Blue1Brown-style diagram | someone explaining at a whiteboard | a polished product animation |
| Main risk | labels drift if the scene changes without re-rendering | tight size budget; phone labels 12–14 px | fiddly camera maths; GSAP transform quirks |

All three share ONE caption script, the same beats and the same embed contract, so a style switcher shows the
same story told three ways.

## The method, end to end, for several styles

Each step ends with the check that proves it is done.

1. **Find the mechanism and one concrete example.** Read the host page (read only). Pick the moment to show
   and ONE real example threaded through every beat (one row, one record, one case, with its real values).
   List what must not be invented (ids, figures, imagery). → Check: you can say each beat as "this object does
   this", with a noun and a verb.

2. **Write the caption script first.** One caption sentence per beat, 3–6 beats per film, in
   `beats.json` (format: `scripts/common/beats.example.json`). Captions are identical in every style. Then run
   the pacing gate and read the floor it prints:
   ```sh
   python3 <skill>/scripts/common/pace_check.py beats.json
   ```
   → Check: every beat OK, and the user has agreed the resulting loop lengths (or shorter captions). Never set a
   loop target separately from the captions; see "Pacing".

3. **Write the brief.** Fill `references/brief-template.md` into `SPEC.md`: feedback quoted, tokens, pacing rule,
   caption script, beats, embed contract with the verbatim snippet, budgets, deliverables. → Check: an agent with
   no other context could build from it.

4. **Directions round (optional, when the user has not seen the styles).** Three agents in parallel, one per
   style, each prototyping the SAME moment of one film (~8–12 s) and shooting stills at 1280 and 390 px. Show
   the stills side by side; the user picks one or keeps all three. → Check: the user's choice is in writing.

5. **Build round.** One agent per style (each continuing its own prototype), all films in that style, writing
   only under `<work>/<style>/final/`. Briefs: `references/agent-briefs.md`. Say the agent count and tier to the
   user before launching. → Check: each returns files, stills, NOTES.md and an honest open-issues list.

6. **Build recipes** (what each style agent actually did; scripts are in `scripts/style-a|b|c/`):
   Two neutral films ship in all three styles, each as `beats.json` plus `style-a/`, `style-b/`, `style-c/`:
   `examples/pizza/` (5 beats, simple) and `examples/expenses/` (6 beats: cards, colour-coded reasons, arrows to a
   second and third panel). Start from the folder for your style.
   - **A.** `cp -R ~/.claude/skills/huashu-art-motion/scripts/engine <A>/engine` and `touch <A>/engine/favicon.ico`.
     Add `engine/ways/way_make.js` (from `scripts/style-a/`), run `beats_js.py beats.json --engine engine --var
     <VAR>` (captions and timing from the shared script, never a hand copy), a scene file `engine/ways/<film>.js`
     that calls `WAY.make({poster, beats, camBase, cam, labels})` and registers `SCENES['<film>']`, and
     `engine/eras_<film>.js` setting `FILM_SIZE=[1280,720]`, `PUNCH=0` (otherwise the engine adds a 0.03 punch-in on
     transitions), `SCENE_LIBS=['ways/way_make.js','ways/<film>_beats.js','ways/<film>.js']`, `SCENE_DIR='ways'`,
     `ERAS=[{id:'<film>',dur:1}]`. Draw NO text on the canvas. The drawing helpers (rounded boxes, dots, lines,
     fades, moves along a path) are written per film; `examples/pizza/style-a/pizza.js` has a small set to copy.
     Then `render_way.py <film> --scale 0.75 --crf 30` → `build.py <film> --meta meta.json` → `pace_check.py
     work/<film>_data.json` → `test_embed.py final/<film>.html:<verdict beat>` (or all at once: `make.sh`).
     After any scene edit, re-render and run `midmove.py` at mid-move times: labels must sit on their objects.
   - **B.** Copy the engine the same way (with the empty `favicon.ico`: under real Chrome its 404 counts as a page
     error and `render.py` exits 1 after writing a good video) and patch `render.py` to
     `chromium.launch(channel='chrome', …)`. Put
     `kit.js` in `engine/demos/_hb/`, write `engine/demos/<film>/board.js` (uses `HB.make()`, anchors events to
     `BEATS[k].t0 + offset`) and `engine/demos/<film>/eras.js` (`FILM_SIZE=[1080,1080]`, `PUNCH=0`, Kalam font face,
     `SCENE_LIBS=['demos/<film>/beats.js','demos/_hb/kit.js','demos/<film>/board.js']`). Then
     `build_beats.py beats.json --engine engine` → `uv run --with playwright python engine/render.py --film
     demos/<film> --fps 30 --crf 12 --out work/<film>_master.mp4` → `build_html.py <film> --beats beats.json`
     (720², 24 fps, lowest CRF that fits) → `test_contract.py final/<film>.html --beats beats.json`. Each film
     ends with a pull-back to the whole board, a ≥ 1 s hold, then an eraser wipe; the empty board is where the loop restarts.
     The last beat's `still` in beats.json is shared by every style and must land before the wipe starts, or the
     poster and the reduced-motion frame show a half-erased board. Objects that move (a scooter, a box) are
     `K.custom` items with `handed: false` whose position is a function of time; give each one an end time, or it
     stays on the board after its job is done.
   - **C.** Start from `examples/pizza/style-c/` (SVG, timeline, theme). Write
     `src/<film>.svg` (one `<svg id="scene" class="scene">` holding `<g id="world">`; tag every `<text>` or its group
     with `data-b="<beat>"`, 1-based, set to the beat in which the camera FIRST shows it) and `src/<film>.js` (camera
     frames `FR` / `ORDER`, each frame with a `w` rect for wide screens and a `t` rect for narrow ones; reveals with
     `R(selector, beat, offset)`, moves with `camTo(i, beat, offset)`, line draws with `draw()`). In the JS, `beat` is
     **0-based** (`B[0]` is beat 1). `R()` is only for words, at offset ≥ 2.5 s: every `R()` call is logged as a word
     reveal and the caption counts as words at offset 0, so `R()` on a wordless shape or at offset 0 fails the
     spacing check. Shapes, movement and words that arrive with the caption use plain `tl.to(…, T(beat, offset))`.
     Wrap any element that has its own `transform` in a parent `<g>` and animate the child. Then
     `build.py beats.json --src src --out final [--css theme.css]` → `test_contract.py final/<film>.html --stills
     <scratch>/stills` → `widthcheck.py`. The runtime (`shell.html`, `shell.css`, `head.js`, `tail.js`) is reused as
     is; to match the host page, put new `:root` tokens (`--panel`, `--ink`, `--muted`, `--line`, `--gold`,
     `--cap-ink`, `--on-gold`, …) in a theme file and pass it with `--css`. For a README or chat picture of a film:
     `gif.py final/<film>.html --beat 4 --from 1.9 --to 8.6 --out film.gif` (or `--still <s>` for a PNG).

7. **Check before showing anyone** (all three builds skipped the last three; do them):
   - pacing gate OK; contract test all pass at 1100 and 360 px in real Chrome; sizes under budget;
   - look at contact sheets of every beat at both widths (`scripts/common/contact_sheet.py`);
   - huashu `film_gate.py` on the A/B mp4s (with the ffprobe shim if needed), red read as explained in `traps.md`;
   - an independent reviewer who did not build it watches each loop at normal speed and writes findings;
   - test inside the real host page (parent side of `references/embed-contract.md`), on a real phone, and in
     Safari (style A/B fallback: poster + numbered captions when H.264 cannot play).

8. **Hand over.** Show the three styles side by side (stills or a switcher page), with the loop lengths, sizes,
   what was invented on the picture (for the user to confirm), and what was not checked.

## Host side: all nine in one slide with a switcher (`scripts/deck/`)

What the worked deck does, and what broke on the way:
1. **Embed, don't link.** Each film goes into the deck as `<script type="text/plain" id="anim-{style}-{way}">`
   with `</script` → `<\/script` and `<!--` → `<\!--` escaped; JS decodes it into `iframe.srcdoc` only when the
   slide is shown (one iframe, built on demand). `embed_anims.py` does this idempotently between
   `<!--ANIM-DATA-START-->` / `<!--ANIM-DATA-END-->` markers, so re-running after a rebuild replaces only the data.
   The deck grew from ~0.3 MB to 4.5 MB.
2. **One slide, two segmented button groups** (Way, Style; `aria-pressed`), plus a "Watch it work" link inside each
   Way's detail panel that sets the way, closes the panel and jumps to the slide.
3. **Play/pause follows the slide:** `go()` dispatches a `deck:slide` event; the switcher posts `anim-play` when
   its slide becomes current (and on iframe load if current), `anim-pause` otherwise.
4. **Gestures over the iframe:** the deck's wheel/key/swipe handlers were refactored into `onWheel(dy,mode)`,
   `onKey(key)`, `onSwipe(dy,dx)`, called both by the deck's own listeners and by the iframe's forwarded
   messages (accept only `e.source === frame.contentWindow`). `howtest2.py` proves one gesture = one slide.
5. **Fit to one laptop screen: narrow the inner layout first, zoom last.** At 1280×800 the films were 740–840 px
   tall at full width, so the caption fell below the screen. What works (`howFit` in `embed_anims.py`): the srcdoc
   iframe is same-origin, so the deck measures `contentDocument.body` height itself. It tries inner widths from the
   box width down to 740 px (binary search, waiting ~90 ms per width because a film may set its layout in JS on
   resize, frame hidden meanwhile) and keeps the widest that fits; only if 740 px is still too tall does it set
   `frame.style.zoom`. Narrowing beats zooming because the caption keeps its size while the picture shrinks.
   Traps met on the way: (a) zoom with `width:100%` widens the inner layout (1126 → 1876 px) and loops down to
   the floor, so always pin `frame.style.width` in px; (b) `documentElement.scrollHeight` never reports less than
   the iframe's current height, so it cannot drive shrinking (measure `body` instead, with the frame made tall);
   (c) measuring in the same tick as the width change reads a stale JS layout. Ask films for a side-by-side layout
   when wide (square pictures) and ≤ 580 px total height at 780 px wide. Phones (< 900 px) do not fit; the slide
   scrolls, with a compact header.
6. **Tests:** `howtest.py` (switching, deep link, arrows), `howtest2.py` (all 9 load and play in real Chrome,
   wheel/key/swipe over the iframe move exactly one slide), plus the deck's own one-gesture-one-slide checks.
   Any deck test that hard-codes slide numbers breaks when the slide is inserted: look slides up by id.

## Agent orchestration (detail in `agent-briefs.md`)

Worked example: 3 Opus direction agents → user kept all three styles → 3 Opus build agents (one per style, each
continuing its own prototype) → 1 agent wrote this skill. Seven agents in total. Each brief carried: the shared
SPEC.md path, the huashu files to read, the style's format in one paragraph, the host page as read only, the
folder it may write to, `channel='chrome'` and the ffmpeg location, the self-check list, and a JSON result schema
that includes `open_issues`. Add next time: one independent reviewer, and a single orchestrator decision on any
conflict all agents raise (here: loop length).

## Worked example

Built on a real client deck (details withheld): a deck comparing three alternative approaches to one process,
each animated in all three styles (3 × 3 films). Everything above
(timings, sizes, traps, heights) comes from that build. Keep your own worked example's files (spec, the films,
each style's NOTES.md) somewhere lasting, outside any session scratchpad, and point to it from your project notes,
not from this skill.

Two neutral examples ship with the skill. `examples/pizza/` (an order going from a phone app to a kitchen
to a door, five beats, 42 s, in all three styles: A 423 KB, B 513 KB, C 21 KB) was the first test of these instructions on a diagram other
than the client deck. `examples/expenses/` (an expense claim checked against written rules, colour-coded, approved and
paid; six beats, 46 s: A 435 KB, B 818 KB, C 23 KB) is the richer one, closer to a real mechanism slide. What they got
wrong is fixed above and listed in `references/traps.md` ("Learned on the pizza example", "Learned on the expenses
example").

## Known traps of the video styles (all with fixes in `traps.md`)

- Playwright's bundled Chromium cannot play H.264: test video embeds with `channel='chrome'`.
- `ffprobe` was missing: put `scripts/common/ffprobe-shim` first on PATH for huashu's `film_gate.py`.
- Style A labels drift after any scene, camera or timing edit unless you re-render the label track.
- huashu's fast-motion gate goes red when long still holds for reading dominate a film (A: 0.034 and 0.007); record it, do not add motion.
- The blue-purple gate stayed green on a dark navy deck; no override was needed.
