# Every script, and what has been run

Every script starts with a one-line comment saying what it does and its inputs; run a Python script with `-h`
(or no arguments) for usage. What was run after client content was stripped, against the worked example's output:
A `build.py` and C `build.py` rebuilt byte-identical files; B `build_html.py` rebuilt a same-size file; the A, B
and C contract tests passed on one film each (28, 34 and all checks); A `render_way.py` rendered stills; A
`pace_check.py`, `midmove.py`, B `build_beats.py`, C `camdbg.py`, `widthcheck.py`, `common/*` ran once each.
Not run: `make.sh` (syntax check only) and `kit.js` (syntax check only; it runs inside the engine).
On a new diagram (the neutral pizza example, 6 Nov 2026), every style end to end: `common/pace_check.py`; C
`build.py --css`, `test_contract.py` (all checks), `widthcheck.py`, `gif.py`; B `build_beats.py`, the engine render,
`build_html.py`, `test_contract.py` (32/32); A `beats_js.py`, `make.sh` (render, build, `pace_check.py`,
`test_embed.py`: no failures), `midmove.py`; huashu `film_gate.py` on both videos (pass, one yellow);
`common/contact_sheet.py`. Again on the expenses example (6 Nov 2026): C `test_contract.py` (all checks), B
`test_contract.py` (32/32), A `make.sh` (no failures) and `midmove.py`, `film_gate.py` (B pass, A yellow), and a
switcher page playing all six films in real Chrome at 1280 and 390 px. On `examples/library-hold/` (Dec 2026): `pace_check.py`,
C `build.py` with and without `--gsap`, `test_contract.py` (all checks, both builds), `offline_check.py`, `gif.py`.

| Script | Use |
|---|---|
| `common/pace_check.py` | Reading-time check on `beats.json`, `.srt` or `.vtt`; prints the shortest running time the captions allow |
| `common/beats.example.json` | The shared beats format (neutral example) |
| `common/contact_sheet.py` | Tile stills into one image to look at |
| `common/ffprobe-shim/ffprobe` | Stand-in for a missing ffprobe (huashu film_gate) |
| `style-a/way_make.js`, `beats_js.py`, `render_way.py`, `build.py`, `pace_check.py`, `test_embed.py`, `midmove.py`, `make.sh`, `player_template.html` | Style A pipeline: label track, captions from beats.json, render, inline, gates, contract test |
| `style-b/kit.js`, `build_beats.py`, `build_html.py`, `test_contract.py`, `player.html` | Style B pipeline: board kit, timing bridge, encode + inline, contract test |
| `style-c/shell.html`, `shell.css`, `head.js`, `tail.js`, `build.py`, `test_contract.py`, `camdbg.py`, `widthcheck.py` | Style C runtime, builder (`--css` theme), contract + timing test, camera and width checks |
| `style-c/gif.py` | GIF of one beat or of the whole loop (or a PNG still) from a built style C film, by seeking in real Chrome |
| `style-c/offline_check.py` | For a film built with `build.py --gsap`: opens it with every web request blocked |
| `style-d/kit.js`, `film_skeleton.html`, `new_film.py`, `render.py`, `film_beats.js`, `fit_durs.py`, `fonts/` | Style D: the shape kit and film plumbing, a plumbing-only start, stills / per-shot sheet with a cut-label check / MP4 renderer (stops if the font is missing), word count from the drawn SVG, durations that pass the reading rule, Outfit (OFL) |
| `style-d/film_player.py`, `test_film_player.py` | One self-contained player from `film.mp4` + `steps.json`: picture preview on hover and drag, numbered ticks, picture list of steps, embed contract; and its browser test (21 checks, run on the bike-share demo film) |
| `examples/loop-promo/film.html` | Style D worked example: a 2-minute promo, 16 shots, public cut only |
| `examples/pizza/`, `examples/expenses/` | Two neutral films in all three styles to start from: `beats.json`, `style-a/` (scene, eras, meta), `style-b/` (board, eras), `style-c/` (SVG, timeline, theme where used) |
| `deck/embed_anims.py`, `howtest.py`, `howtest2.py` | Host side: embed all films + switcher slide + zoom-to-fit into a stacked-slide deck; tests (labels and anchor ids are the worked deck's, change first) |

Dependencies: `uv`, Google Chrome, ffmpeg (styles A, B and D), node (style D), Pillow for contact sheets, the
`huashu-art-motion` skill (engine for A and B, `film_gate.py`, `storyboard_lint.py`).
