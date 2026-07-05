"""
CLI entry point for pdf-chapters command.

Usage:
    pdf-chapters detect book.pdf
    pdf-chapters split book.pdf --output ./chapters/
    pdf-chapters text chapter.pdf
"""

import argparse
import json
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(
        description="Detect and split book PDFs into chapters.",
    )
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # detect command
    detect_parser = subparsers.add_parser("detect", help="Detect chapter boundaries")
    detect_parser.add_argument("pdf_path", help="Path to the PDF file")
    detect_parser.add_argument("--json", action="store_true", help="Output as JSON")

    # split command
    split_parser = subparsers.add_parser("split", help="Split PDF into chapter files")
    split_parser.add_argument("pdf_path", help="Path to the PDF file")
    split_parser.add_argument("-o", "--output", default="./chapters", help="Output directory")
    split_parser.add_argument("--include-text", action="store_true",
                              help="Also extract text for each chapter")

    # text command
    text_parser = subparsers.add_parser("text", help="Extract text from a PDF")
    text_parser.add_argument("pdf_path", help="Path to the PDF file")
    text_parser.add_argument("-o", "--output", default=None, help="Output file (default: stdout)")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    pdf_path = Path(args.pdf_path)
    if not pdf_path.exists():
        print(f"Error: File not found: {pdf_path}", file=sys.stderr)
        sys.exit(1)

    if args.command == "detect":
        _cmd_detect(pdf_path, args)
    elif args.command == "split":
        _cmd_split(pdf_path, args)
    elif args.command == "text":
        _cmd_text(pdf_path, args)


def _cmd_detect(pdf_path, args):
    from .detector import get_chapter_ranges

    chapters = get_chapter_ranges(pdf_path)

    if not chapters:
        print("No chapters detected.")
        sys.exit(1)

    if args.json:
        print(json.dumps(chapters, ensure_ascii=False, indent=2))
    else:
        print(f"Detected {len(chapters)} chapters:\n")
        for ch in chapters:
            print(f"  Ch {ch['chapter_number']:>3}  pp. {ch['start_page']:>4}–{ch['end_page']:<4}  ({ch['page_count']} pages)  {ch['title']}")


def _cmd_split(pdf_path, args):
    from .detector import get_chapter_ranges
    from .splitter import split_chapters
    from .extractor import extract_text

    output_dir = Path(args.output)

    chapters = get_chapter_ranges(pdf_path)
    if not chapters:
        print("No chapters detected.")
        sys.exit(1)

    paths = split_chapters(pdf_path, chapters, output_dir)
    print(f"\nSplit {len(paths)} chapters → {output_dir}")

    if args.include_text:
        for path in paths:
            result = extract_text(path)
            txt_path = path.with_suffix('.txt')
            txt_path.write_text(result['text'], encoding='utf-8')
            print(f"  {path.name} → {txt_path.name} ({len(result['text'])} chars)")


def _cmd_text(pdf_path, args):
    from .extractor import extract_text

    result = extract_text(pdf_path)

    if args.output:
        Path(args.output).write_text(result['text'], encoding='utf-8')
        print(f"Extracted {result['page_count']} pages → {args.output}")
    else:
        print(result['text'])


if __name__ == "__main__":
    main()
