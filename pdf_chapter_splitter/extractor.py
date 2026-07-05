"""
Text extraction from chapter PDFs.
"""

import logging
from pathlib import Path
from typing import Union

import fitz

logger = logging.getLogger(__name__)


def extract_text(pdf_path: Union[str, Path]) -> dict:
    """
    Extract text content from a PDF file.

    Args:
        pdf_path: Path to the PDF file.

    Returns:
        dict with:
        - text: str (full concatenated text)
        - pages: list of dicts with 'page_num' (1-based) and 'text'
        - page_count: int
    """
    pdf_path = Path(pdf_path)

    doc = fitz.open(str(pdf_path))
    full_text = []
    pages = []

    for page_num in range(doc.page_count):
        page = doc[page_num]
        page_text = page.get_text()
        pages.append({
            "page_num": page_num + 1,
            "text": page_text,
        })
        full_text.append(page_text)

    page_count = doc.page_count
    doc.close()

    logger.info(f"Extracted text from {page_count} pages in {pdf_path.name}")

    return {
        "text": "\n\n".join(full_text),
        "pages": pages,
        "page_count": page_count,
    }
