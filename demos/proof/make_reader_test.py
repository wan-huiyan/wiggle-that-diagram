#!/usr/bin/env python3
"""Builds three files that ask a reader the same question. reader-test-1.html shows the static diagram first and
reader-test-2.html the loop, each for 36 seconds; reader-test-3.html shows no picture. A reader gets one file, so nobody
can see the other version. Standard library only. Run from anywhere; --check compares instead of writing."""
import base64, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

def data(name, kind):
    return f'data:{kind};base64,' + base64.b64encode((HERE / name).read_bytes()).decode()

PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>One picture, one question</title>
<style>
body{margin:0;background:#fff;color:#222;font:18px/1.5 system-ui,sans-serif}
main{max-width:960px;margin:0 auto;padding:24px 16px}
button{font:inherit;padding:10px 22px;border-radius:8px;border:2px solid #334;background:#334;color:#fff;cursor:pointer}
img{width:100%;height:auto;display:block}
textarea{box-sizing:border-box;width:100%;font:inherit;padding:10px;margin:8px 0}
.small{font-size:13px;color:#666;margin-top:40px}
[hidden]{display:none}
</style>
</head>
<body>
<main>
<section id="start">
  <p>@@INTRO@@</p>
  <button id="go" type="button">Start</button>
</section>
<section id="view" hidden><img id="pic" alt=""><p id="left" aria-live="off"></p></section>
<section id="ask" hidden>
  <label for="answer"><b>You have just placed a hold on a book. What has to happen before you can take it home?</b> List the steps in order, in your own words.</label>
  <textarea id="answer" rows="6"></textarea>
  <button id="copy" type="button">Copy my answer</button>
  <p id="done" role="status"></p>
  <textarea id="out" rows="4" readonly hidden></textarea>
</section>
</main>
<script>
(() => {
const CODE = '@@CODE@@', PICTURE = '@@PICTURE@@', ALT = "@@ALT@@", SECONDS = 36, $ = id => document.getElementById(id);
$('go').onclick = () => {
  $('start').hidden = true;
  if (!PICTURE) { $('ask').hidden = false; $('answer').focus(); return; }
  $('view').hidden = false;
  $('pic').alt = ALT; $('pic').src = PICTURE;   // set only now, so the loop starts at its first step
  const end = Date.now() + SECONDS * 1000;
  const tick = () => {
    const s = Math.ceil((end - Date.now()) / 1000);
    if (s > 0) { $('left').textContent = s + ' seconds left'; setTimeout(tick, 250); return; }
    $('view').hidden = true; $('pic').removeAttribute('src'); $('ask').hidden = false; $('answer').focus();
  };
  tick();
};
$('copy').onclick = () => {
  const line = CODE + ' | ' + $('answer').value.replace(/\s+/g, ' ').trim();
  $('out').value = line; $('out').hidden = false; $('out').select();
  const say = t => { $('done').textContent = t; };
  if (navigator.clipboard) navigator.clipboard.writeText(line).then(() => say('Copied. Paste it back to whoever sent you this.'), () => say('Copy the line below and send it back.'));
  else say('Copy the line below and send it back.');
};
})();
</script>
</body>
</html>
"""

SEE = ('You will see one picture about how a library hold works, for 36 seconds. Then it goes away and you answer one '
       'question from memory. Please do not take a screenshot or notes.')
VERSIONS = {
    '1': (SEE, 'library-hold-diagram.svg', 'image/svg+xml',
          "Four boxes joined by arrows: reader places a hold, catalogue finds a copy, van takes it to the reader's branch, "
          'reader is told and collects.'),
    '2': (SEE, 'library-hold.gif', 'image/gif',
          'A loop in four steps with a caption under each: Priya asks for a book from her phone, the catalogue finds a copy '
          'on a shelf at Hill Street, a van takes it to Elm branch, Priya gets a message and collects it within seven days.'),
    '3': ('One question about how a library hold works. Please answer it without looking anything up.', None, None, ''),
}

def build(code):
    intro, name, kind, alt = VERSIONS[code]
    page = PAGE
    for mark, text in (('INTRO', intro), ('CODE', code), ('PICTURE', data(name, kind) if name else ''), ('ALT', alt)):
        page = page.replace(f'@@{mark}@@', text)
    return page

if __name__ == '__main__':
    for code in VERSIONS:
        out, page = HERE / f'reader-test-{code}.html', build(code)
        if sys.argv[1:] == ['--check']:
            if not out.is_file() or out.read_text(encoding='utf-8') != page:
                sys.exit(f'{out.name} is out of date: run demos/proof/make_reader_test.py')
        else:
            out.write_text(page, encoding='utf-8')
            print(f'{out.name}: {out.stat().st_size // 1024} KB')
