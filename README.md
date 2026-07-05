# pdf-chapter-splitter

Detect chapter boundaries in book PDFs and split into individual chapter files with text extraction.

## Features

- **Chapter detection** — finds "第X章", "Chapter N", "Part I" patterns
- **TOC page filtering** — skips table of contents pages during detection
- **PDF splitting** — creates individual chapter PDF files
- **Text extraction** — extracts full text per chapter
- **Configurable** — custom patterns, title length limits, preamble handling

## Installation

```bash
pip install -e .
```

## Quick Start

### Python API

```python
from pdf_chapter_splitter import get_chapter_ranges, split_chapters, extract_text

# 1. Detect chapters and get page ranges
chapters = get_chapter_ranges("book.pdf")
# [
#   {"chapter_number": 0, "title": "Preface / 前言", "start_page": 0, "end_page": 4, "page_count": 5},
#   {"chapter_number": 1, "title": "第一章 传播学概述", "start_page": 5, "end_page": 24, "page_count": 20},
#   ...
# ]

# 2. Split into individual chapter PDFs
paths = split_chapters("book.pdf", chapters, output_dir="./chapters/")
# Creates: chapter_0.pdf, chapter_1.pdf, ...

# 3. Extract text from a chapter
result = extract_text("./chapters/chapter_1.pdf")
# {"text": "...", "pages": [{"page_num": 1, "text": "..."}, ...], "page_count": 20}
```

### CLI

```bash
# Detect chapters
pdf-chapters detect book.pdf
#   Ch   0  pp.    0–4    (5 pages)  Preface / 前言
#   Ch   1  pp.    5–24   (20 pages)  第一章 传播学概述
#   ...

# Split into chapter PDFs
pdf-chapters split book.pdf --output ./chapters/

# Split + extract text
pdf-chapters split book.pdf --output ./chapters/ --include-text

# Extract text only
pdf-chapters text chapter.pdf --output chapter.txt
```

### Standalone Script

```bash
python main.py book.pdf                          # detect only
python main.py book.pdf --split --output ./out/  # detect + split
python main.py book.pdf --split --text           # detect + split + text
```

## Custom Configuration

```python
from pdf_chapter_splitter import ChapterDetectionConfig, get_chapter_ranges

config = ChapterDetectionConfig(
    patterns=[r"Chapter\s+\d+", r"Part\s+[IVX]+"],  # English-only
    min_chapters=3,
    max_title_length=80,
    include_preamble=False,
)

chapters = get_chapter_ranges("book.pdf", config=config)
```

## Package Structure

```
pdf_chapter_splitter/
├── __init__.py     # Public API exports
├── config.py       # ChapterDetectionConfig dataclass
├── detector.py     # detect_chapters(), detect_toc_pages(), get_chapter_ranges()
├── splitter.py     # split_chapters()
├── extractor.py    # extract_text()
└── cli.py          # CLI: pdf-chapters
```

## Dependencies

| Core |
|------|
| `PyMuPDF>=1.24.0` |

## License

MIT
