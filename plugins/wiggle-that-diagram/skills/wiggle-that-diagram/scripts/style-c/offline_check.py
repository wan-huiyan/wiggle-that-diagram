#!/usr/bin/env python3
# Style C check for a film meant to work with no network (built with build.py --gsap): opens it in real Chrome with every web request blocked. Inputs: html paths.
"""uv run --with playwright python offline_check.py final/film1.html [...]
Fails if the page asks the web for anything, if the animation does not start and move, or if Outfit is not the font drawn."""
import pathlib, re, sys
from playwright.sync_api import sync_playwright

if len(sys.argv) < 2:
    sys.exit(__doc__)
bad = []
with sync_playwright() as p:
    br = p.chromium.launch(channel="chrome")
    for f in sys.argv[1:]:
        asked, errs = [], []
        ctx = br.new_context(viewport={"width": 1280, "height": 900})
        ctx.route(re.compile(r"^https?:"), lambda route: (asked.append(route.request.url), route.abort()))
        pg = ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(pathlib.Path(f).resolve().as_uri()); pg.wait_for_timeout(2500)
        r = pg.evaluate("""async()=>{await document.fonts.ready;return {moves:!!window.__anim&&__anim.playing()&&__anim.time()>0.5,
            font:[...document.fonts].some(x=>x.family.replace(/["']/g,'')==='Outfit'&&x.status==='loaded')}}""")
        for name, ok, detail in (("asks the web for nothing", not asked, asked[:3]), ("the animation plays", r["moves"], ""),
                                 ("Outfit is loaded", r["font"], ""), ("no page errors", not errs, errs[:3])):
            print(("  ok   " if ok else "  FAIL ") + f"{f}: {name}" + (f"  {detail}" if not ok and detail else ""))
            if not ok:
                bad.append(f"{f}: {name}")
        ctx.close()
    br.close()
print("all checks passed" if not bad else f"{len(bad)} FAILED")
sys.exit(1 if bad else 0)
