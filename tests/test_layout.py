from pathlib import Path

from ebooklib import epub
from pypdf import PdfReader

import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from layout import parse_poems, build_epub, build_print_pdf  # noqa: E402

SAMPLE = Path(__file__).resolve().parents[1] / "sample" / "poems.txt"
COVER = Path(__file__).resolve().parents[1] / "sample" / "cover.jpg"


def test_parse_poems_count_and_titles():
    poems = parse_poems(SAMPLE)
    assert len(poems) == 4
    assert poems[0].title == "Зимнее утро"
    assert poems[1].title == "Парус"
    assert poems[0].lines[0].startswith("Мороз и солнце")


def test_parse_poems_strips_blank_edges():
    poems = parse_poems(SAMPLE)
    for poem in poems:
        assert poem.lines[0].strip() != ""
        assert poem.lines[-1].strip() != ""


def test_build_epub_has_one_chapter_per_poem(tmp_path):
    poems = parse_poems(SAMPLE)
    out = tmp_path / "book.epub"
    build_epub(poems, "Тестовый сборник", "Автор", COVER, out)
    assert out.exists()

    book = epub.read_epub(str(out))
    html_items = [i for i in book.get_items() if i.get_type() == 9]  # ITEM_DOCUMENT
    poem_chapters = [i for i in html_items if i.file_name.startswith("poem_")]
    assert len(poem_chapters) == len(poems)

    first_content = poem_chapters[0].get_content().decode("utf-8")
    assert poems[0].title in first_content


def test_build_print_pdf_has_cover_plus_title_plus_poem_pages(tmp_path):
    poems = parse_poems(SAMPLE)
    out = tmp_path / "book.pdf"
    build_print_pdf(poems, "Тестовый сборник", "Автор", COVER, out)
    assert out.exists()

    reader = PdfReader(str(out))
    # cover page + title page + one page per poem
    assert len(reader.pages) == 2 + len(poems)


def test_build_print_pdf_without_cover_still_works(tmp_path):
    poems = parse_poems(SAMPLE)
    out = tmp_path / "book_nocover.pdf"
    build_print_pdf(poems, "Тестовый сборник", "Автор", None, out)
    reader = PdfReader(str(out))
    assert len(reader.pages) == 1 + len(poems)
