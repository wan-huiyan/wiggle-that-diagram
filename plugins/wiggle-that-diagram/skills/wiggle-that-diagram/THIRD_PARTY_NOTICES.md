# Third-party notices

## huashu-art-motion

Styles A and B of this skill are built to run inside a copy of the huashu-art-motion engine
(https://github.com/alchaincyf/huashu-art-motion), and their scripts follow its conventions. The engine itself is
not redistributed here: install huashu-art-motion and copy its `scripts/engine` as SKILL.md describes.

MIT License

Copyright (c) 2026 alchaincyf (花叔 · 花生)

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

## Runtime dependencies (loaded, not bundled)

- GSAP 3.12.5 from cdnjs (style C), https://gsap.com, under its standard licence: https://gsap.com/standard-license.
  It is not MIT and no copy of it is in this repository. `build.py --gsap` copies a file the user supplies, with its
  licence header, into the page it builds; the user is then the one putting GSAP on a page, and its licence applies.
- Outfit and Kalam fonts from Google Fonts (styles A–C) — SIL Open Font License 1.1.

## Bundled

- Outfit (Regular, Bold) in `scripts/style-d/fonts/`, for style D and for pages built with `build.py --gsap`. Copyright 2021 The Outfit Project Authors
  (https://github.com/Outfitio/Outfit-Fonts), SIL Open Font License 1.1; the full licence is
  `scripts/style-d/fonts/Outfit-OFL.txt`.
