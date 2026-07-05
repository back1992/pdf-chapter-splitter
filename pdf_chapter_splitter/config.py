"""
Configuration for chapter detection.
"""

from dataclasses import dataclass, field
from typing import List


@dataclass
class ChapterDetectionConfig:
    """Settings for detecting chapter boundaries in a PDF."""

    # Chapter title patterns (regex, matched against text blocks)
    patterns: List[str] = field(default_factory=lambda: [
        r"第[一二三四五六七八九十百千0-9]+章",     # Chinese: 第一章, 第二章
        r"第[一二三四五六七八九十百千0-9]+部分",   # Chinese: 第一部分
        r"模块[0-9]+",                              # Chinese: 模块1
        r"Chapter\s+\d+",                           # English: Chapter 1
        r"CHAPTER\s+\d+",                           # English: CHAPTER 1
        r"Part\s+[IVX0-9]+",                        # English: Part I
    ])

    # Minimum / maximum number of chapters expected
    min_chapters: int = 2
    max_chapters: int = 100

    # Font size threshold for chapter titles (if font info available)
    font_size_threshold: float = 14.0

    # Maximum title length (chapter titles are short)
    max_title_length: int = 500

    # Whether to include a preamble chapter (pages before first detected chapter)
    include_preamble: bool = True

    # Whether to include appendices
    include_appendix: bool = True

    # TOC detection patterns
    toc_patterns: List[str] = field(default_factory=lambda: [
        r'目\s*录',
        r'目\s*次',
        r'contents',
        r'table\s+of\s+contents',
    ])
