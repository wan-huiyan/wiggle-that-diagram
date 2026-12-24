# wiggle-that-diagram demos

Two made-up loop examples (below), the front-page proof (`proof/`), and two style D films (`films/`).

## The proof on the front page (`proof/`)

One static diagram (`proof/library-hold-diagram.svg`, the same file as the skill's `examples/library-hold/diagram.svg`)
and the live loop one agent made from it (`final/library-hold.html`, `proof/library-hold.gif`). Made-up names.
The output of the runs is in the skill's
`examples/library-hold/results.txt`. From the skill folder:

```bash
E=examples/library-hold
python3 scripts/common/pace_check.py $E/beats.json
python3 scripts/style-c/build.py $E/beats.json --src $E/style-c --out out --css $E/style-c/theme.css
uv run --with playwright python scripts/style-c/test_contract.py out/library-hold.html
uv run --with playwright python scripts/style-c/gif.py out/library-hold.html --out library-hold.gif --width 960 --fps 6 --colors 64
```

### Does the loop help a reader? Not run yet

`proof/reader-test.html` shows one person the static diagram (`#a`) or the loop (`#b`) for 36 seconds, one full loop, then
asks what has to happen between placing a hold and taking the book home. It is one file, works offline and can be sent as it is.
Nobody has taken it, so there is no result. Rebuild it with `python3 proof/make_reader_test.py`.

1. **Whom to ask:** 10 people who have not seen this page or the pictures; send 5 the file opened with `#a` and 5 with `#b`, one version each.
2. **How to count:** for each reply, count how many of three steps are there in the right order (a copy is found, it travels to your branch, you are told), 0 to 3; compare the two averages and how many of each 5 got all three. With 5 a side only a wide gap means anything.

If a link with `#a` or `#b` cannot be sent (a file attachment drops it), open it without: it picks one at random and shows the letter.

## Two data films (`films/`)

Silent, captioned films rendered to MP4 from one SVG page each. Every figure is invented.

| Film | Length | Source | Preview |
|---|---|---|---|
| `films/bike-share.mp4`: by 9:00, 40 of the 60 station docks are empty | 58 s | `films/bike-share.html` | `films/bike-share.gif` (2.2× speed, from 0:27) |
| `films/library.mp4`: loans rose most at the branches nearest a closed one | 29 s | `films/library.html` | `films/library.gif` (1.5× speed, from 0:14) |

`final/films.html` plays both on the live site; the Pages build copies the MP4s and the `*-poster.jpg` stills into
`films/` beside it. Both film pages load `films/kit.js` and `films/fonts/` (copies of the skill's `scripts/style-d/`). Re-check and re-render
from `films/` (`K` is the skill's `scripts` folder):

```bash
K=$(cd ../../plugins/wiggle-that-diagram/skills/wiggle-that-diagram/scripts && pwd)
node $K/style-d/film_beats.js bike-share.html && python3 $K/common/pace_check.py beats.public.json
uv run --with playwright --with pillow python $K/style-d/render.py bike-share.html --video bike-share-master.mp4 --variant public
```

The MP4s here are re-encoded for the web (`ffmpeg -crf 28 -movflags +faststart`). Each film throws at load time if
its drawn counts do not add up (bikes leaving must equal free office docks; lit spines must equal the figure).

`final/bike-share-player.html` is the bike-share film in the player with picture previews (`films/film-player.gif`
shows it in use). Rebuild and test it from `films/`:

```bash
python3 $K/style-d/film_player.py bike-share.mp4 bike-share-steps.json --css player-theme.css --title "Why the station docks run empty by 9:00" --out ../final/bike-share-player.html
uv run --with playwright python $K/style-d/test_film_player.py ../final/bike-share-player.html
```

## Loops

Two made-up examples for the [`wiggle-that-diagram`](../plugins/wiggle-that-diagram/skills/wiggle-that-diagram/SKILL.md)
skill, each in all three styles. Live, with a switcher (whiteboard first): <https://wan-huiyan.github.io/wiggle-that-diagram/>

## How an expense claim gets checked (`expenses/`)

Ana snaps three receipts, written rules check each one, each gets a colour and a reason, the manager approves the
amber dinner, the approved lines fill the report and finance pays it. Six beats, 46 s loops, one `expenses/beats.json`.
Every name and amount is invented.

| Style | Film | Size | Source |
|---|---|---|---|
| Whiteboard (B) | `final/expenses-whiteboard.html` | 818 KB | `expenses/style-b/board.js`, `eras.js` |
| Diagram clip (A) | `final/expenses-diagram.html` | 435 KB | `expenses/style-a/expenses.js`, `eras_expenses.js`, `meta.json` |
| Live SVG (C) | `final/expenses.html` | 23 KB | `expenses/style-c/expenses.svg`, `expenses.js` (default theme) |

`expenses.gif` is the whiteboard at 2× speed (made with ffmpeg from the B master video), and `expenses-live.gif` is
step 3 of the live style (`gif.py final/expenses.html --beat 3 --from 1.9 --to 8.1`; it stops before the taxi's arrow
back to Ana starts, so the held last frame is clean). `gallery/whiteboard.gif` is `expenses.gif` padded to 16:9 with its own background and started at frame 70, so it
does not open on an empty board. Build the films like the pizza below, with `expenses/beats.json`, `--var EX_BEATS` for A and no `--css` for C.

## How a pizza order travels

Sam orders one margherita in an app, the order prints as a ticket in the kitchen, a driver collects the box,
the app tracks the driver on a map, and the box reaches 12 Elm Street. Five beats, one caption script, three styles.
Every name, number and address is invented.

| Style | Film | Size | Source |
|---|---|---|---|
| Live SVG (C) | `final/pizza.html` | 21 KB | `style-c/pizza.svg`, `style-c/pizza.js`, `style-c/theme.css` |
| Diagram clip (A) | `final/pizza-diagram.html` | 423 KB | `style-a/pizza.js`, `style-a/eras_pizza.js`, `style-a/meta.json` |
| Whiteboard (B) | `final/pizza-whiteboard.html` | 513 KB | `style-b/board.js`, `style-b/eras.js` |

All three are 42 s loops built from `beats.json`. `final/index.html` is the switcher page for both demos; `pizza.gif` is step 4 of
the live style. The same sources ship inside the skill as `examples/pizza/` and `examples/expenses/`.

Rebuild and check, from this folder (`S` is the skill's `scripts` folder):

```bash
S=$(cd ../plugins/wiggle-that-diagram/skills/wiggle-that-diagram/scripts && pwd)   # absolute, so it still works after a cd
python3 $S/common/pace_check.py beats.json
```

Style C:

```bash
python3 $S/style-c/build.py beats.json --src style-c --out final --css style-c/theme.css
uv run --with playwright python $S/style-c/test_contract.py final/pizza.html --stills /tmp/pizza-stills
uv run --with playwright python $S/style-c/gif.py final/pizza.html --beat 4 --from 1.9 --to 8.6 --out pizza.gif
```

Styles A and B need a copy of the [huashu-art-motion](https://github.com/alchaincyf/huashu-art-motion) engine
(`ENG` below), with an empty `favicon.ico` in it; the steps are in SKILL.md, step 6. In short:

```bash
# A: work folder W holds engine/, meta.json
cp $S/style-a/way_make.js style-a/pizza.js $W/engine/ways/ && cp style-a/eras_pizza.js $W/engine/ && cp style-a/meta.json $W/
python3 $S/style-a/beats_js.py beats.json --engine $W/engine --var PZ_BEATS
(cd $W && SKILL=$S/style-a VERDICT_pizza=5 sh $S/style-a/make.sh pizza)   # SKILL: else make.sh uses ~/.claude/skills; -> $W/final/pizza.html
# B: engine with render.py patched to channel='chrome' and kit.js in demos/_hb/
python3 $S/style-b/build_beats.py beats.json --engine $ENG && cp style-b/board.js style-b/eras.js $ENG/demos/pizza/
uv run --with playwright python $ENG/render.py --film demos/pizza --fps 30 --crf 12 --out work/pizza_master.mp4
python3 $S/style-b/build_html.py pizza --beats beats.json --work work --out final   # -> final/pizza-whiteboard.html
```
