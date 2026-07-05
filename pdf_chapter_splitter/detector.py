"""
Chapter boundary detection for PDF books.

Detects "第X章" / "Chapter N" patterns and returns a list of chapters
with page ranges.
"""

import re
import logging
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Union

import fitz

from .config import ChapterDetectionConfig

logger = logging.getLogger(__name__)


@dataclass
class ChapterCandidate:
    """A detected chapter with its page number and title."""
    page_number: int
    title: str


def detect_toc_pages(pdf_path: Union[str, Path], config: Optional[ChapterDetectionConfig] = None) -> set:
    """
    Detect table of contents pages in the PDF.

    Args:
        pdf_path: Path to the PDF file.
        config: Detection config (uses defaults if None).

    Returns:
        Set of page numbers that are TOC pages.
    """
    config = config or ChapterDetectionConfig()
    doc = fitz.open(str(pdf_path))
    toc_pages = set()

    for page_num in range(doc.page_count):
        page = doc[page_num]
        text = page.get_text()

        for pattern in config.toc_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                toc_pages.add(page_num)
                break

    doc.close()
    return toc_pages


def detect_chapters(
    pdf_path: Union[str, Path],
    config: Optional[ChapterDetectionConfig] = None,
) -> List[ChapterCandidate]:
    """
    Detect chapter boundaries in a PDF book.

    Scans each page for chapter title patterns (e.g. "第一章", "Chapter 1"),
    skipping TOC pages and overly long lines.

    Args:
        pdf_path: Path to the PDF file.
        config: Detection config (uses defaults if None).

    Returns:
        List of ChapterCandidate objects sorted by page number.
    """
    config = config or ChapterDetectionConfig()
    pdf_path = Path(pdf_path)

    doc = fitz.open(str(pdf_path))
    toc_pages = detect_toc_pages(pdf_path, config)

    # Compile the primary chapter pattern (第X章 style)
    chapter_pattern = re.compile(r'^第[一二三四五六七八九十百零〇]+章\s+')

    candidates = []

    for page_num in range(doc.page_count):
        if page_num in toc_pages:
            continue

        page = doc[page_num]
        blocks = page.get_text("blocks")

        for block in blocks:
            if block[6] != 0:  # not a text block
                continue

            text = block[4].strip()

            # Skip lines that are too long (chapter titles are short)
            if len(text) > config.max_title_length:
                continue

            # Skip TOC-like entries (dots + page number)
            if re.search(r'\.\.\..*\d+$', text):
                continue
            if re.search(r'…+.*\d+$', text):
                continue
            if re.search(r'\d+\s*$', text) and len(text) > 30:
                continue

            # Check chapter pattern match
            if chapter_pattern.search(text):
                title = re.sub(r'\s+', ' ', text).strip()
                candidates.append(ChapterCandidate(
                    page_number=page_num,
                    title=title,
                ))

    doc.close()

    # Deduplicate consecutive candidates with same title
    if not candidates:
        return []

    deduped = [candidates[0]]
    for candidate in candidates[1:]:
        if candidate.title != deduped[-1].title:
            deduped.append(candidate)

    deduped.sort(key=lambda c: c.page_number)
    return deduped


def get_chapter_ranges(
    pdf_path: Union[str, Path],
    config: Optional[ChapterDetectionConfig] = None,
) -> List[dict]:
    """
    Detect chapters and compute page ranges for each.

    This is the main entry point — it combines detection with range calculation.

    Args:
        pdf_path: Path to the PDF file.
        config: Detection config (uses defaults if None).

    Returns:
        List of dicts:
        [
            {
                "chapter_number": 0,
                "title": "Preface / 前言",
                "start_page": 0,
                "end_page": 4,
                "page_count": 5,
            },
            {
                "chapter_number": 1,
                "title": "第一章 传播学概述",
                "start_page": 5,
                "end_page": 24,
                "page_count": 20,
            },
            ...
        ]
    """
    config = config or ChapterDetectionConfig()
    pdf_path = Path(pdf_path)

    candidates = detect_chapters(pdf_path, config)

    if not candidates:
        return []

    doc = fitz.open(str(pdf_path))
    total_pages = doc.page_count
    doc.close()

    chapters_data = []
    for i, candidate in enumerate(candidates):
        start_page = candidate.page_number
        end_page = candidates[i + 1].page_number - 1 if i + 1 < len(candidates) else total_pages - 1

        chapters_data.append({
            "chapter_number": i + 1,
            "title": candidate.title,
            "start_page": start_page,
            "end_page": end_page,
            "page_count": end_page - start_page + 1,
        })

    # Optionally include preamble (pages before first chapter)
    if config.include_preamble and chapters_data and chapters_data[0]["start_page"] > 0:
        preamble_pages = chapters_data[0]["start_page"]
        chapters_data.insert(0, {
            "chapter_number": 0,
            "title": "Preface / 前言",
            "start_page": 0,
            "end_page": preamble_pages - 1,
            "page_count": preamble_pages,
        })
        for i, ch in enumerate(chapters_data):
            ch["chapter_number"] = i

    return chapters_data
