# Put a finished style D film in a player with a picture preview on the progress bar. Input: the film's .mp4 and a steps.json; output: one self-contained .html.
"""A film player whose progress bar shows where you are going before you let go.

  uv run --with playwright python film_player.py film.mp4 steps.json --out film-player.html [--css theme.css] [--title "..."]
  (playwright is not needed: plain `python3 film_player.py ...` works too; ffmpeg is.)

steps.json: {"steps": [{"t": 0, "label": "Every dock is full", "still": 9.8}, {"t": 12.8, "label": "..."}]}
  t      when the step starts, in seconds (a shot start: add up the film page's DURS). The first is 0.
  label  a few words, what the viewer sees
  still  optional: the time of the step's picture. Default: 0.7 s before the next step, when everything has arrived.

What the viewer gets: hover over the bar or drag it and the picture, time and name of that step appear above the pointer;
numbered ticks under the bar; a picture list of the steps to jump from. In a deck it follows references/embed-contract.md.
The film is re-encoded with a keyframe at every step, so a jump lands at once (--keep-encoding skips that).
"""
import argparse, base64, html, json, pathlib, re, shutil, subprocess, sys, tempfile

PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>@@TITLE@@</title>
<style>
:root{--bg:#f6efe8;--surface:#fffaf4;--sunk:#ecdfd2;--line:#cdbfb1;--ink:#241c17;--ink-2:#5f5148;--accent:#b84f42;--on-accent:#fff;--font:system-ui,-apple-system,"Segoe UI",sans-serif;--k:13px}
*{box-sizing:border-box}html,body{margin:0;background:var(--bg)}
#player{display:grid;grid-template-columns:minmax(0,1fr) minmax(230px,30%);gap:18px;padding:2px;font-family:var(--font);color:var(--ink)}
video{display:block;width:100%;aspect-ratio:16/9;border-radius:14px;border:1.5px solid var(--line);background:var(--sunk)}
.bar{display:flex;align-items:flex-start;gap:10px;margin-top:10px}
.bar button{font:700 16px var(--font);height:36px;padding:0 14px;border-radius:99px;border:1.5px solid var(--line);background:var(--surface);color:var(--ink);cursor:pointer;min-width:76px}
#time{font-size:16px;font-variant-numeric:tabular-nums;white-space:nowrap;padding-top:8px}
.track{position:relative;flex:1;min-width:0;height:54px}
#seek{-webkit-appearance:none;appearance:none;display:block;width:100%;height:36px;margin:0;background:transparent;cursor:pointer;touch-action:none;--fill:linear-gradient(90deg,var(--accent) calc(var(--k) + (100% - 2*var(--k))*var(--p,0)),var(--line) 0)}
#seek::-webkit-slider-runnable-track{height:8px;border-radius:9px;background:var(--fill)}
#seek::-moz-range-track{height:8px;border-radius:9px;background:var(--fill)}
#seek::-webkit-slider-thumb{-webkit-appearance:none;width:26px;height:26px;margin-top:-9px;border-radius:50%;background:var(--accent);border:4px solid var(--surface);box-shadow:0 0 0 1.5px var(--accent)}
#seek::-moz-range-thumb{box-sizing:border-box;width:26px;height:26px;border-radius:50%;background:var(--accent);border:4px solid var(--surface);box-shadow:0 0 0 1.5px var(--accent)}
.ticks span{position:absolute;top:36px;transform:translateX(-50%);font-size:14px;font-weight:700;color:var(--ink-2);pointer-events:none}
.ticks span:before{content:"";position:absolute;left:50%;top:-7px;width:2px;height:7px;margin-left:-1px;background:var(--ink-2)}
#preview{position:absolute;bottom:60px;width:min(250px,60vw);padding:7px;border-radius:13px;background:var(--surface);border:1.5px solid var(--line);box-shadow:0 10px 30px rgba(0,0,0,.22);opacity:0;pointer-events:none;transition:opacity .15s;z-index:2}
#preview.show{opacity:1}#preview img{display:block;width:100%;aspect-ratio:16/9;object-fit:cover;border-radius:8px}#preview b{display:block;font-size:16px;line-height:1.3;margin-top:6px}
.steps{display:flex;flex-direction:column;gap:4px}
.steps button{display:grid;grid-template-columns:84px 24px 1fr auto;align-items:center;gap:9px;padding:3px 9px 3px 3px;border:1.5px solid transparent;border-radius:10px;background:none;font-family:var(--font);color:var(--ink);text-align:left;cursor:pointer}
.steps button:hover{background:var(--sunk)}.steps button.on{background:var(--sunk);border-color:var(--accent)}
.steps img{width:84px;aspect-ratio:16/9;object-fit:cover;border-radius:7px;border:1px solid var(--line)}
.steps i{display:grid;place-items:center;width:24px;height:24px;border-radius:50%;background:var(--line);font:800 13px var(--font)}.steps .on i{background:var(--accent);color:var(--on-accent)}
.steps b{font-size:16px;line-height:1.2}.steps small{font-size:14px;color:var(--ink-2);font-variant-numeric:tabular-nums}
button:focus-visible,#seek:focus-visible{outline:3px solid var(--accent);outline-offset:2px;border-radius:12px}
@media (max-width:760px){#player{grid-template-columns:minmax(0,1fr)}.bar{flex-wrap:wrap}.track{order:-1;flex:1 0 100%}}
@@CSS@@
</style></head><body>
<div id="player"><div class="film">
  <video id="film" muted playsinline preload="auto" poster="@@POSTER@@" src="@@VIDEO@@" aria-label="@@TITLE@@"></video>
  <div class="bar"><button type="button" id="play">Play</button>
    <div class="track"><input type="range" id="seek" min="0" max="@@TOTAL@@" step="0.1" value="0" aria-label="Move through the film">
      <div class="ticks" aria-hidden="true">@@TICKS@@</div><div id="preview" aria-hidden="true"><img alt=""><b></b></div></div>
    <span id="time"></span></div></div>
  <div class="steps" role="group" aria-label="Steps of the film">@@STEPS@@</div></div>
<script>
(() => {
  const $ = i => document.getElementById(i), film = $('film'), play = $('play'), seek = $('seek'), box = $('preview'), steps = [...document.querySelectorAll('[data-t]')];
  const T = +seek.max, K = 13, still = matchMedia('(prefers-reduced-motion: reduce)').matches, inDeck = window.parent !== window;
  const clamp = (x, a, b) => Math.max(a, Math.min(b, x)), mm = t => Math.floor(t / 60) + ':' + String(Math.floor(t % 60)).padStart(2, '0');
  const at = t => steps.reduce((k, b, i) => +b.dataset.t <= t + .05 ? i : k, 0), name = b => b.querySelector('b').textContent;
  const label = () => { play.textContent = film.paused || film.ended ? 'Play' : 'Pause'; };
  const go = () => { if (film.ended) film.currentTime = 0; const q = film.play(); if (q) q.catch(label); };
  const show = t => { const k = at(t); seek.value = t; seek.style.setProperty('--p', t / T); $('time').textContent = mm(t) + ' / ' + mm(T);
    seek.setAttribute('aria-valuetext', mm(t) + ', step ' + (k + 1) + ': ' + name(steps[k])); steps.forEach((b, i) => b.classList.toggle('on', i === k)); };
  const preview = t => { const b = steps[at(t)], w = seek.offsetWidth, half = box.offsetWidth / 2, film0 = film.getBoundingClientRect(), s0 = seek.getBoundingClientRect();
    const x = K + (w - 2 * K) * t / T;   // the centre of the round handle, which stops K px short of each end
    box.style.left = clamp(x, film0.left - s0.left + half, film0.right - s0.left - half) - half + 'px';   // never past the film's own edges
    box.querySelector('img').src = b.querySelector('img').src; box.querySelector('b').textContent = mm(t) + '  ' + name(b); box.classList.add('show'); };
  let drag = false, was = false;
  const jump = t => { film.currentTime = t; show(t); };
  const drop = () => { if (!drag) return; drag = false; box.classList.remove('show'); seek.blur(); if (was) go(); };   // blur: the arrow keys go back to the deck
  ['play', 'pause', 'ended'].forEach(n => film.addEventListener(n, label));
  film.addEventListener('timeupdate', () => { if (!drag) show(film.currentTime); });
  play.addEventListener('click', () => film.paused || film.ended ? go() : film.pause());
  seek.addEventListener('pointerdown', () => { drag = true; was = !film.paused && !film.ended; film.pause(); });
  seek.addEventListener('input', () => { const t = +seek.value; jump(t); if (drag) preview(t); });
  ['pointerup', 'pointercancel', 'change'].forEach(n => seek.addEventListener(n, drop));
  seek.addEventListener('pointermove', e => { if (drag || e.pointerType === 'touch') return; const r = seek.getBoundingClientRect(), k = r.width * K / seek.offsetWidth;   // r.width: a deck may scale the page
    preview(clamp((e.clientX - r.left - k) / (r.width - 2 * k) * T, 0, T)); });
  seek.addEventListener('pointerleave', () => { if (!drag) box.classList.remove('show'); });
  seek.addEventListener('keydown', e => { const d = { ArrowLeft: -5, ArrowDown: -5, ArrowRight: 5, ArrowUp: 5, Home: -T, End: T }[e.key]; if (!d) return;
    e.preventDefault(); e.stopPropagation(); jump(clamp(film.currentTime + d, 0, T)); });
  ['touchstart', 'touchmove', 'touchend'].forEach(n => seek.addEventListener(n, e => e.stopPropagation(), { passive: true }));   // a drag on the bar is not a swipe
  steps.forEach(b => b.addEventListener('click', () => { const on = !film.paused && !film.ended; jump(on || !inDeck ? +b.dataset.t + .05 : +b.dataset.still); if (on || (!inDeck && !still)) go(); }));
  show(0);
  if (inDeck) addEventListener('message', e => { if (e.source !== window.parent || !e.data) return;
    if (e.data.type === 'anim-play' && !still) go(); if (e.data.type === 'anim-pause') film.pause(); });
  else if (!still) go();
  let h0 = 0; const size = () => { const h = Math.ceil(document.documentElement.getBoundingClientRect().height); if (inDeck && h !== h0) parent.postMessage({ type: 'anim-height', h: h0 = h }, '*'); };
  new ResizeObserver(size).observe(document.documentElement); addEventListener('load', size);
  window.__anim = { film, seek, preview: box, steps, total: T };
})();
</script>
@@FORWARD@@
</body></html>
"""


def run(*a):
    r = subprocess.run([str(x) for x in a], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"{a[0]} failed:\n{r.stderr[-1500:]}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("film"); ap.add_argument("steps"); ap.add_argument("--out", default="film-player.html")
    ap.add_argument("--css", help="extra CSS, e.g. :root{--bg:#0c1a21;--accent:#ff9a3c}"); ap.add_argument("--title", default="Film")
    ap.add_argument("--keep-encoding", action="store_true"); ap.add_argument("--crf", type=int, default=27, help="27 keeps flat drawings sharp; lower is larger")
    a = ap.parse_args()
    ff = shutil.which("ffmpeg") or str(pathlib.Path.home() / ".local/bin/ffmpeg")
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", subprocess.run([ff, "-i", a.film], capture_output=True, text=True).stderr)
    if not m:
        sys.exit(f"cannot read the length of {a.film}")
    total = round(int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3]), 1)
    steps = json.loads(pathlib.Path(a.steps).read_text())["steps"]; ts = [s["t"] for s in steps]
    if not ts or ts[0] != 0 or any(y <= x for x, y in zip(ts, ts[1:])) or ts[-1] >= total:
        sys.exit(f"steps must start at 0, go up, and end before the film does ({total} s): {ts}")
    for s, end in zip(steps, ts[1:] + [total]):
        s.setdefault("still", round(max(s["t"], end - 0.7), 2))
        if not s["t"] <= s["still"] < end:
            sys.exit(f"the picture of '{s['label']}' ({s['still']} s) is outside its own step ({s['t']} to {end} s)")
    b64 = lambda p, mime: f"data:{mime};base64," + base64.b64encode(pathlib.Path(p).read_bytes()).decode()
    with tempfile.TemporaryDirectory() as d:
        pics = []
        for n, s in enumerate(steps):
            run(ff, "-y", "-ss", s["still"], "-i", a.film, "-frames:v", 1, "-vf", "scale=400:-2", "-q:v", 5, f"{d}/{n}.jpg"); pics.append(b64(f"{d}/{n}.jpg", "image/jpeg"))
        run(ff, "-y", "-ss", steps[0]["still"], "-i", a.film, "-frames:v", 1, "-vf", "scale=1280:-2", "-q:v", 5, f"{d}/poster.jpg")
        mp4 = a.film
        if not a.keep_encoding:
            mp4 = f"{d}/film.mp4"
            run(ff, "-y", "-i", a.film, "-an", "-c:v", "libx264", "-crf", a.crf, "-preset", "slow", "-pix_fmt", "yuv420p", "-g", 120, "-force_key_frames", ",".join(map(str, ts)), "-movflags", "+faststart", mp4)
        esc = html.escape; mm = lambda t: f"{int(t // 60)}:{int(t % 60):02d}"
        contract = (pathlib.Path(__file__).resolve().parents[2] / "references/embed-contract.md").read_text()
        parts = {
            "TITLE": esc(a.title), "CSS": pathlib.Path(a.css).read_text() if a.css else "", "TOTAL": str(total), "POSTER": b64(f"{d}/poster.jpg", "image/jpeg"), "VIDEO": b64(mp4, "video/mp4"),
            "TICKS": "".join(f'<span style="left:calc(var(--k) + (100% - 2*var(--k))*{t / total:.4f})">{n}</span>' for n, t in enumerate(ts, 1)),
            "STEPS": "".join(f'<button type="button" data-t="{s["t"]}" data-still="{s["still"]}"><img src="{p}" alt=""><i>{n}</i><b>{esc(s["label"])}</b><small>{mm(s["t"])}</small></button>' for n, (s, p) in enumerate(zip(steps, pics), 1)),
            "FORWARD": re.search(r"```html\n(<script>\n\(function\(\)\{ if \(window\.parent.*?</script>)", contract, re.S)[1],
        }
    out = pathlib.Path(a.out); out.write_text(re.sub(r"@@([A-Z]+)@@", lambda m: parts[m[1]], PAGE))
    print(f"{out}: {len(steps)} steps, {mm(total)}, {out.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
