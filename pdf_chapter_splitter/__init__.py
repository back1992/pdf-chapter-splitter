"""
pdf_chapter_splitter - Detect chapter boundaries in book PDFs and split into individual files.

Quick start:
    from pdf_chapter_splitter import get_chapter_ranges, split_chapters

    chapters = get_chapter_ranges("book.pdf")
    # [{'chapter_number': 0, 'title': 'Preface', 'start_page': 0, ...}, ...]

    split_chapters("book.pdf", chapters, output_dir="./chapters/")
    # Creates: chapter_0.pdf, chapter_1.pdf, ...
"""

__version__ = "1.0.0"

from .config import ChapterDetectionConfig
from .detector import (
    ChapterCandidate,
    detect_toc_pages,
    detect_chapters,
    get_chapter_ranges,
)
from .splitter import split_chapters
from .extractor import extract_text

__all__ = [
    # Config
    "ChapterDetectionConfig",
    # Detection
    "ChapterCandidate",
    "detect_toc_pages",
    "detect_chapters",
    "get_chapter_ranges",
    # Splitting
    "split_chapters",
    # Text extraction
    "extract_text",
]
