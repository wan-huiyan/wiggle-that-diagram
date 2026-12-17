# Check a built film player in real Chromium: hover, drag, keys, jumps, edges, phone width, inside a scaled deck. Input: the player .html.
"""uv run --with playwright python test_film_player.py film-player.html [--shot out.png]    (exit 1 on any failure)"""
import argparse, asyncio, json, pathlib, sys, tempfile

HOST = """<!doctype html><body style="margin:0;background:#888"><div style="transform:scale(.6);transform-origin:0 0;width:1500px"><iframe id="f" style="width:1500px;height:900px;border:0"></iframe></div>
<script>window.got=[];addEventListener('message',e=>got.push(e.data));document.getElementById('f').srcdoc=%s</script>"""


async def main():
    from playwright.async_api import async_playwright
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument("player"); ap.add_argument("--shot"); a = ap.parse_args()
    f = pathlib.Path(a.player).resolve(); bad = []
    def ok(name, v, extra=""):
        print(("ok   " if v else "FAIL ") + name, extra); bad.extend([] if v else [name])
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for w in (1200, 390):
            pg = await b.new_page(viewport={"width": w, "height": 800}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
            await pg.goto(f.as_uri()); await pg.wait_for_function("__anim.film.readyState >= 2"); await pg.evaluate("__anim.film.pause()")
            total, starts = await pg.evaluate("[__anim.total, __anim.steps.map(s => +s.dataset.t)]")
            r = await pg.locator("#seek").bounding_box(); y = r["y"] + r["height"] / 2; X = lambda t: r["x"] + 13 + (r["width"] - 26) * t / total
            st = lambda: pg.evaluate("""(() => { const p = __anim.preview, q = p.getBoundingClientRect(), v = __anim.film.getBoundingClientRect();
              return {on: p.classList.contains('show'), img: __anim.steps.findIndex(s => s.querySelector('img').src === p.querySelector('img').src), inside: q.left >= v.left - 1 && q.right <= v.right + 1, t: __anim.film.currentTime, text: p.querySelector('b').textContent}; })()""")
            await pg.mouse.move(r["x"] + 5, y - 120); seen = []
            before = (await st())["t"]
            for k, t in enumerate(starts):
                end = (starts + [total])[k + 1]; await pg.mouse.move(X((t + end) / 2), y); s = await st(); seen.append(s["on"] and s["img"] == k and s["inside"])
            ok(f"{w}px hover shows each step's own picture, inside the film", all(seen), seen); ok(f"{w}px hover does not move the film", (await st())["t"] == before)
            await pg.mouse.move(X(0), y); await pg.mouse.down(); drag = []
            for t in (total * .4, total * .75, total): await pg.mouse.move(X(t), y, steps=4); s = await st(); drag.append(s["on"] and s["inside"] and abs(s["t"] - t) < .4)
            if w == 1200 and a.shot: await pg.mouse.move(X(total * .6), y); await pg.wait_for_timeout(500); await pg.screenshot(path=a.shot)
            ok(f"{w}px drag moves film and preview together", all(drag), drag); await pg.mouse.up(); await pg.mouse.move(r["x"] + 5, y - 150)
            ok(f"{w}px preview goes away on release", not (await st())["on"])
            ok(f"{w}px no sideways scroll", await pg.evaluate("document.documentElement.scrollWidth <= innerWidth"))
            if w == 390 and a.shot: await pg.screenshot(path=a.shot.replace(".png", "-phone.png"), full_page=True)
            await pg.locator("[data-t]").nth(2).click(); await pg.wait_for_timeout(300); t = (await st())["t"]; ok(f"{w}px a step in the list jumps there", starts[2] <= t < starts[2] + 1.5, round(t, 2))
            ok(f"{w}px no page errors", not errs, errs); await pg.close()
        pg = await b.new_page(viewport={"width": 1000, "height": 700})
        with tempfile.TemporaryDirectory() as d:
            h = pathlib.Path(d) / "host.html"; h.write_text(HOST % json.dumps(f.read_text()).replace("</", "<\\/")); await pg.goto(h.as_uri()); await pg.wait_for_timeout(1500)
            fr = pg.frames[1]; ok("in a deck: starts paused", await fr.evaluate("__anim.film.paused && __anim.film.currentTime === 0"))
            await pg.evaluate("document.getElementById('f').contentWindow.postMessage({type:'anim-play'},'*')"); await pg.wait_for_timeout(700); ok("in a deck: anim-play plays", await fr.evaluate("!__anim.film.paused"))
            await pg.evaluate("document.getElementById('f').contentWindow.postMessage({type:'anim-pause'},'*')"); await pg.wait_for_timeout(200); ok("in a deck: anim-pause pauses", await fr.evaluate("__anim.film.paused"))
            r = await fr.locator("#seek").bounding_box(); k = 13 * .6
            await pg.mouse.move(r["x"] + k + (r["width"] - 2 * k) * .5, r["y"] + r["height"] / 2); ok("in a scaled deck: hover at the middle reads the middle", await fr.evaluate("(() => { const m = __anim.preview.querySelector('b').textContent.match(/(\\d+):(\\d+)/); return Math.abs(+m[1] * 60 + +m[2] - __anim.total / 2) < 1.5; })()"))
            await fr.locator("#seek").focus(); await pg.evaluate("got.length = 0"); t0 = await fr.evaluate("__anim.film.currentTime"); await pg.keyboard.press("ArrowRight"); await pg.wait_for_timeout(200)
            ok("in a deck: an arrow on the bar moves 5 s and not the slide", await fr.evaluate(f"Math.abs(__anim.film.currentTime - {t0} - 5) < .3") and not await pg.evaluate("got.some(m => m.type === 'deck-key')"))
            await fr.evaluate("__anim.seek.blur()"); await pg.keyboard.press("ArrowRight"); await pg.wait_for_timeout(200); ok("in a deck: an arrow elsewhere goes to the deck", await pg.evaluate("got.some(m => m.type === 'deck-key')"))
        await pg.close(); c = await b.new_context(reduced_motion="reduce"); pg = await c.new_page(); await pg.goto(f.as_uri()); await pg.wait_for_timeout(900); ok("reduced motion: does not start by itself", await pg.evaluate("__anim.film.paused"))
        await b.close()
    sys.exit(f"{len(bad)} failed: {bad}" if bad else 0)

asyncio.run(main())
