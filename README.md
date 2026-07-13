# poetry-book-layout

Turns a plain-text poetry collection into a print-ready PDF and an EPUB, in one command. No InDesign, no manual page-by-page layout.

## Why

Typesetting a poem collection by hand (EPUB + a separate print layout) is repetitive: same title page, same per-poem structure, same centered verse. This script does both formats from one source file, so the author only edits text, not layout.

## Quick start

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

.venv/bin/python3 layout.py sample/poems.txt \
  --title "Избранное" \
  --author "Автор" \
  --cover sample/cover.jpg \
  --out-dir output
```

Produces:
- `output/book.epub` — EPUB with a cover, table of contents, one chapter per poem
- `output/book_print.pdf` — A5 print-ready PDF: cover page, title page, one poem per page, centered verse

## Input format

`poems.txt`: poems separated by a line containing only `====`. The first line of each poem is its title, everything after is the body. Line breaks are preserved exactly — poetry line breaks matter, unlike prose.

```
Зимнее утро
Мороз и солнце; день чудесный!
Еще ты дремлешь, друг прелестный...

====

Парус
Белеет парус одинокой
В тумане моря голубом!..
```

See `sample/poems.txt` for a working example (4 public-domain poems).

## Customizing layout

`layout.py` uses `reportlab` styles (`title_style`, `poem_title_style`, `line_style`) for the print PDF and inline CSS for the EPUB — both are plain Python/CSS, easy to hand off font, size, or page-size (A5/A4/6x9in) changes.

## Tests

```bash
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python3 -m pytest tests/ -v
```

5 tests cover parsing, EPUB chapter structure, and PDF page counts (with and without a cover).
