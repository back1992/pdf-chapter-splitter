"""
Split a book PDF into individual chapter PDF files.
"""

import logging
from pathlib import Path
from typing import List, Union

import fitz

logger = logging.getLogger(__name__)


def split_chapters(
    pdf_path: Union[str, Path],
    chapters: List[dict],
    output_dir: Union[str, Path],
) -> List[Path]:
    """
    Split a book PDF into individual chapter PDF files.

    Args:
        pdf_path: Path to the source book PDF.
        chapters: List of chapter dicts with 'chapter_number', 'start_page', 'end_page'.
            (as returned by get_chapter_ranges())
        output_dir: Directory where chapter PDFs will be saved.

    Returns:
        List of output file paths (one per chapter).
    """
    pdf_path = Path(pdf_path)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    doc = fitz.open(str(pdf_path))
    output_paths = []

    for chapter in chapters:
        start_page = chapter['start_page']
        end_page = chapter['end_page']
        chapter_number = chapter['chapter_number']

        if start_page >= end_page:
            logger.warning(f"Skipping chapter {chapter_number}: invalid page range ({start_page}-{end_page})")
            continue

        # Create new PDF with chapter pages
        chapter_doc = fitz.open()
        for page_num in range(start_page, end_page + 1):
            if page_num < doc.page_count:
                chapter_doc.insert_pdf(doc, from_page=page_num, to_page=page_num)

        output_path = output_dir / f"chapter_{chapter_number}.pdf"
        chapter_doc.save(str(output_path))
        chapter_doc.close()

        output_paths.append(output_path)
        logger.info(f"Chapter {chapter_number}: pages {start_page}-{end_page} → {output_path.name}")

    doc.close()

    logger.info(f"Split {len(output_paths)} chapters from {pdf_path.name}")
    return output_paths
