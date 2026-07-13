#!/usr/bin/env python3
"""Layout a plain-text poetry collection into an EPUB and a print-ready PDF.

Input format (poems.txt): poems separated by a line containing only "====".
The first non-empty line of each poem is its title; the rest is the body,
with line breaks preserved exactly as written (poetry, not prose).
"""
import argparse
import uuid
from dataclasses import dataclass
from pathlib import Path

from ebooklib import epub
from reportlab.lib.pagesizes import A5
from reportlab.lib.units import cm
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    PageBreak,
    Image,
)

SEPARATOR = "===="


@dataclass
class Poem:
    title: str
    lines: list


def parse_poems(path: Path) -> list:
    text = path.read_text(encoding="utf-8")
    blocks = [b.strip("\n") for b in text.split(SEPARATOR)]
    poems = []
    for block in blocks:
        stripped_lines = [ln for ln in block.split("\n")]
        # drop leading/trailing blank lines
        while stripped_lines and not stripped_lines[0].strip():
            stripped_lines.pop(0)
        while stripped_lines and not stripped_lines[-1].strip():
            stripped_lines.pop()
        if not stripped_lines:
            continue
        title = stripped_lines[0].strip()
        body = stripped_lines[1:]
        poems.append(Poem(title=title, lines=body))
    return poems


def build_epub(poems, title, author, cover_path, output_path):
    book = epub.EpubBook()
    book.set_identifier(str(uuid.uuid4()))
    book.set_title(title)
    book.set_language("ru")
    book.add_author(author)

    if cover_path and Path(cover_path).exists():
        book.set_cover(Path(cover_path).name, Path(cover_path).read_bytes())

    chapters = []
    for i, poem in enumerate(poems, start=1):
        body_html = "".join(f"<p>{line}</p>" if line.strip() else "<br/>" for line in poem.lines)
        chapter = epub.EpubHtml(
            title=poem.title,
            file_name=f"poem_{i:03d}.xhtml",
            lang="ru",
        )
        chapter.content = f"<h2>{poem.title}</h2>{body_html}"
        book.add_item(chapter)
        chapters.append(chapter)

    book.toc = tuple(chapters)
    book.add_item(epub.EpubNcx())
    book.add_item(epub.EpubNav())

    style = "p { text-align: center; margin: 0.2em 0; } h2 { text-align: center; }"
    css = epub.EpubItem(uid="style", file_name="style/main.css", media_type="text/css", content=style)
    book.add_item(css)
    for chapter in chapters:
        chapter.add_item(css)

    book.spine = ["nav"] + chapters
    epub.write_epub(str(output_path), book)


def build_print_pdf(poems, title, author, cover_path, output_path):
    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=A5,
        leftMargin=2.2 * cm,
        rightMargin=2.2 * cm,
        topMargin=2.5 * cm,
        bottomMargin=2.5 * cm,
        title=title,
        author=author,
    )
    title_style = ParagraphStyle("BookTitle", fontSize=22, leading=26, alignment=TA_CENTER, spaceAfter=12)
    author_style = ParagraphStyle("BookAuthor", fontSize=14, leading=18, alignment=TA_CENTER)
    poem_title_style = ParagraphStyle("PoemTitle", fontSize=15, leading=19, alignment=TA_CENTER, spaceAfter=14)
    line_style = ParagraphStyle("PoemLine", fontSize=12, leading=18, alignment=TA_CENTER)

    story = []
    if cover_path and Path(cover_path).exists():
        # subtract default frame padding (6pt/side) on top of the doc margins
        max_w = A5[0] - doc.leftMargin - doc.rightMargin - 12
        max_h = A5[1] - doc.topMargin - doc.bottomMargin - 12
        img = Image(str(cover_path))
        scale = min(max_w / img.imageWidth, max_h / img.imageHeight)
        img.drawWidth = img.imageWidth * scale
        img.drawHeight = img.imageHeight * scale
        story.append(img)
        story.append(PageBreak())

    story.append(Spacer(1, 4 * cm))
    story.append(Paragraph(title, title_style))
    story.append(Paragraph(author, author_style))
    story.append(PageBreak())

    for poem in poems:
        story.append(Paragraph(poem.title, poem_title_style))
        for line in poem.lines:
            story.append(Paragraph(line if line.strip() else "&nbsp;", line_style))
        story.append(PageBreak())

    doc.build(story)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("poems_file", type=Path, help="Path to poems.txt")
    parser.add_argument("--title", required=True)
    parser.add_argument("--author", required=True)
    parser.add_argument("--cover", type=Path, default=None)
    parser.add_argument("--out-dir", type=Path, default=Path("output"))
    args = parser.parse_args()

    args.out_dir.mkdir(parents=True, exist_ok=True)
    poems = parse_poems(args.poems_file)
    if not poems:
        raise SystemExit(f"No poems found in {args.poems_file}")

    epub_path = args.out_dir / "book.epub"
    pdf_path = args.out_dir / "book_print.pdf"
    build_epub(poems, args.title, args.author, args.cover, epub_path)
    build_print_pdf(poems, args.title, args.author, args.cover, pdf_path)

    print(f"Poems: {len(poems)}")
    print(f"EPUB: {epub_path}")
    print(f"Print PDF: {pdf_path}")


if __name__ == "__main__":
    main()
