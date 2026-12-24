#!/usr/bin/env bash
# check.sh - every cheap, offline, deterministic check for wiggle-that-diagram, one line each.
#
#   bash scripts/check.sh
#
# Output: PASS / FAIL + name per check, then "N checks passed" (and "K failed" when any). Exit 1 if anything FAILed.
# Needs python3 and node. The browser tests (style-*/test_contract.py, style-c/offline_check.py) need Chrome and are run by hand.

set -u
ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
cd "$ROOT" || exit 2
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
PY=${PYTHON:-python3}
export PYTHONDONTWRITEBYTECODE=1

PASSED=0; FAILED=0
indent() { sed 's/^/        /' | head -"${1:-12}"; }
pass() { printf 'PASS  %s\n' "$1"; PASSED=$((PASSED + 1)); }
fail() { printf 'FAIL  %s\n' "$1"; FAILED=$((FAILED + 1)); [ -n "${2:-}" ] && printf '%s\n' "$2" | indent; return 0; }

# check NAME cmd...  -> PASS when the command exits 0
check() { local name=$1; shift; local out; out=$("$@" 2>&1); local rc=$?
  if [ $rc -eq 0 ]; then pass "$name"; else fail "$name" "exit $rc: $(printf '%s\n' "$out" | tail -8)"; fi; }

# Syntax check a set of JS files. Files using import/export are copied to .mjs so node parses them as modules.
js_syntax() { local name=$1; shift; local bad="" n=0 f
  for f in "$@"; do n=$((n + 1)); local t=$f
    if grep -qE '^(import|export) ' "$f"; then t="$TMP/esm$n.mjs"; cp "$f" "$t"; fi
    node --check "$t" >/dev/null 2>"$TMP/err" || bad="$bad$f: $(head -1 "$TMP/err")"$'\n'
  done
  if [ -z "$bad" ]; then pass "$name ($n files)"; else fail "$name" "$bad"; fi; }

WIG=plugins/wiggle-that-diagram/skills/wiggle-that-diagram

PYFILES=$(find $WIG/scripts -name '*.py'; echo $WIG/scripts/common/ffprobe-shim/ffprobe)
js_syntax "node --check scripts + example JS (style C head/tail are fragments, left out)" \
  $(find $WIG/scripts $WIG/examples -name '*.js' ! -name head.js ! -name tail.js)
# shellcheck disable=SC2086
check "every Python script compiles" "$PY" -c 'import sys; [compile(open(f).read(), f, "exec") for f in sys.argv[1:]]' $PYFILES
check "bash -n style-a/make.sh" bash -n $WIG/scripts/style-a/make.sh
check "pace_check.py on beats.example.json" "$PY" $WIG/scripts/common/pace_check.py $WIG/scripts/common/beats.example.json
check "pace_check.py on the pizza demo beats" "$PY" $WIG/scripts/common/pace_check.py $WIG/examples/pizza/beats.json
check "pace_check.py on the expenses demo beats" "$PY" $WIG/scripts/common/pace_check.py $WIG/examples/expenses/beats.json
# The check also reads subtitles from any tool: one set passes, one rushed set and one rushed film must not.
check "pace_check.py passes readable subtitles (.vtt)" "$PY" $WIG/scripts/common/pace_check.py $WIG/examples/captions/ok.vtt
rejects() { local out; out=$("$PY" $WIG/scripts/common/pace_check.py "$1" 2>&1); [ $? -eq 1 ] && case $out in *"SOME BEATS FAIL"*) return 0;; esac; printf '%s\n' "$out"; return 1; }
check "pace_check.py rejects rushed subtitles (.srt)" rejects $WIG/examples/captions/rushed.srt
check "pace_check.py counts words in other alphabets (rushed Russian)" rejects $WIG/examples/captions/rushed-ru.srt
check "pace_check.py rejects the library-hold film cut to 4 s a step" rejects $WIG/examples/library-hold/beats.rushed.json
check "pace_check.py on the library-hold film" "$PY" $WIG/scripts/common/pace_check.py $WIG/examples/library-hold/beats.json
pace_never_passes_unread() { local f="$TMP/pace"; mkdir -p "$f"
  cp $WIG/examples/captions/rushed.srt "$f/_rushed.srt"
  printf 'WEBVTT\n\nNOTES-1\n00:00.000 --> 00:00.500\nfar too many words to read here\n\n2\n00:01.000 --> 00:20.000\nhello there\n' > "$f/id.vtt"
  rejects "$f/_rushed.srt" && rejects "$f/id.vtt" || return 1
  printf '{"film":{"beats":[]}}' > "$f/none.json"
  ! "$PY" $WIG/scripts/common/pace_check.py "$f/none.json" >/dev/null 2>&1 || { echo "a film with no beats passed"; return 1; }; }
check "pace_check.py never passes captions it did not read" pace_never_passes_unread
# --gsap puts the caller's library and the font in the page. A stand-in library is enough here; the real
# no-network run is scripts/style-c/offline_check.py (needs Chrome).
style_c_offline() { local E=$WIG/examples/library-hold out f
  printf '/*! GSAP stand-in\n * @license test only\n */\nwindow.gsapStandIn=1;\n' > "$TMP/gsap.min.js"
  out=$("$PY" $WIG/scripts/style-c/build.py $E/beats.json --src $E/style-c --out "$TMP/off" --gsap "$TMP/gsap.min.js" 2>&1) || { printf '%s\n' "$out"; return 1; }
  f="$TMP/off/library-hold.html"
  grep -q '@license test only' "$f" && grep -q 'window.gsapStandIn=1' "$f" || { echo "the library and its licence header are not in the page"; return 1; }
  grep -q 'data:font/ttf;base64,' "$f" && grep -q 'SIL Open Font License' "$f" || { echo "the font or its notice is not in the page"; return 1; }
  ! grep -qE '(src|href)="https?:' "$f" || { echo "the page still links to the web"; return 1; }
  echo 'window.nothing=1' > "$TMP/bare.js"
  ! "$PY" $WIG/scripts/style-c/build.py $E/beats.json --src $E/style-c --out "$TMP/off2" --gsap "$TMP/bare.js" >/dev/null 2>&1 || { echo "a library without its licence header was accepted"; return 1; }; }
check "style C --gsap builds a page with no links to the web" style_c_offline

# style_c_rebuild NAME [CSS] -> build the example's live film and compare with the published one, byte for byte.
style_c_rebuild() {
  local name=$1 E=$WIG/examples/$1 out
  if [ -n "${2:-}" ]; then out=$("$PY" $WIG/scripts/style-c/build.py $E/beats.json --src $E/style-c --out "$TMP/$name" --css "$E/style-c/$2" 2>&1)
  else out=$("$PY" $WIG/scripts/style-c/build.py $E/beats.json --src $E/style-c --out "$TMP/$name" 2>&1); fi
  if [ $? -ne 0 ]; then fail "style C rebuild of $name" "$(printf '%s\n' "$out" | tail -6)"; return; fi
  if cmp -s "$TMP/$name/$name.html" demos/final/$name.html; then pass "style C build.py rebuilds demos/final/$name.html byte for byte"
  else fail "style C rebuild differs from demos/final/$name.html (rebuild the demo or fix the builder)"; fi
}
style_c_rebuild pizza theme.css
style_c_rebuild expenses            # default theme, no --css
style_c_rebuild library-hold theme.css

# Style D: count the words the example film actually draws, then the reading-pace gate must pass on every shot.
style_d_pace() { local out
  out=$(node $WIG/scripts/style-d/film_beats.js $WIG/examples/loop-promo/film.html --out "$TMP" 2>&1) \
    || { fail "style D film_beats.js on examples/loop-promo" "$(printf '%s\n' "$out" | tail -6)"; return; }
  out=$("$PY" $WIG/scripts/common/pace_check.py "$TMP/beats.public.json" 2>&1)
  if [ $? -eq 0 ]; then pass "style D example film passes the reading-pace gate (film_beats.js + pace_check.py)"
  else fail "style D example film fails the reading-pace gate" "$(printf '%s\n' "$out" | tail -8)"; fi
}
style_d_pace

check "the reader test page matches the diagram and the loop it embeds" "$PY" demos/proof/make_reader_test.py --check

# The version lives in three places; they must agree.
versions() { "$PY" - <<'PY'
import json, re, sys
m = json.load(open('.claude-plugin/marketplace.json'))['plugins'][0]['version']
p = json.load(open('plugins/wiggle-that-diagram/.claude-plugin/plugin.json'))['version']
s = re.search(r'^\s*version:\s*"?([^"\s]+)', open('plugins/wiggle-that-diagram/skills/wiggle-that-diagram/SKILL.md').read(), re.M).group(1)
sys.exit(0 if m == p == s else f'marketplace {m}, plugin.json {p}, SKILL.md {s}')
PY
}
check "versions agree: marketplace.json, plugin.json, SKILL.md" versions

echo
if [ $FAILED -gt 0 ]; then echo "$PASSED checks passed, $FAILED FAILED"; exit 1; fi
echo "$PASSED checks passed"
