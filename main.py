"""
Standalone usage example for pdf-chapter-splitter.

Run:
    python main.py book.pdf
    python main.py book.pdf --split --output ./chapters/
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from pdf_chapter_splitter import get_chapter_ranges, split_chapters, extract_text


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Detect and split book PDF chapters")
    parser.add_argument("pdf", nargs="?", default="099619-01-66670-7.pdf", help="Path to book PDF")
    parser.add_argument("-o", "--output", default=None, help="Output directory for split chapters")
    parser.add_argument("-s", "--split", action="store_true", default=True, help="Split into chapter PDFs (default: True)")
    parser.add_argument("-t", "--text", action="store_true", default=True, help="Extract text per chapter (default: True)")
    parser.add_argument("--json", action="store_true", help="Output chapter info as JSON")
    args = parser.parse_args()
    
    # Set default output path based on PDF name if not provided
    if args.output is None:
        pdf_stem = Path(args.pdf).stem
        args.output = f"./{pdf_stem}_chapters"

    if not Path(args.pdf).exists():
        print(f"Error: File not found: {args.pdf}")
        sys.exit(1)

    # Detect chapters
    chapters = get_chapter_ranges(args.pdf)

    if not chapters:
        print("❌ No chapters detected.")
        sys.exit(1)

    # Display results
    if args.json:
        import json
        print(json.dumps(chapters, ensure_ascii=False, indent=2))
    else:
        print(f"✅ Detected {len(chapters)} chapters:\n")
        for ch in chapters:
            print(f"  Ch {ch['chapter_number']:>3}  pp. {ch['start_page']:>4}–{ch['end_page']:<4}  ({ch['page_count']} pages)  {ch['title']}")

    # Split if requested
    if args.split:
        output_dir = Path(args.output)
        paths = split_chapters(args.pdf, chapters, output_dir)
        print(f"\n📂 Split {len(paths)} chapters → {output_dir}")

        # Extract text if requested
        if args.text:
            for path in paths:
                result = extract_text(path)
                txt_path = path.with_suffix('.txt')
                txt_path.write_text(result['text'], encoding='utf-8')
                print(f"  {path.name} → {txt_path.name} ({len(result['text']):,} chars)")


if __name__ == "__main__":
    main()
