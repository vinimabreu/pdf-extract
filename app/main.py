"""Command-line entry point.

    python -m app.main samples/invoice_scanned.pdf
    python -m app.main invoice.pdf --ocr textract --extractor bedrock --out out.json
"""

from __future__ import annotations

import argparse
import sys

from . import pipeline


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pdf-extract",
        description="Turn a PDF document into validated structured JSON (OCR + extractor).",
    )
    parser.add_argument("pdf", help="path to the PDF to process")
    parser.add_argument(
        "--ocr",
        choices=["local", "textract"],
        default="local",
        help="OCR backend (default: local = text layer + Tesseract)",
    )
    parser.add_argument(
        "--extractor",
        choices=["rules", "anthropic", "bedrock"],
        default="rules",
        help="extractor backend (default: rules = key-free regex)",
    )
    parser.add_argument("--out", help="write JSON here instead of stdout")
    parser.add_argument(
        "--show-text", action="store_true", help="include the raw OCR text in the output"
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        result = pipeline.run(args.pdf, ocr=args.ocr, extractor=args.extractor)
    except Exception as exc:  # surface a clean message, not a traceback
        print(f"error: {exc}", file=sys.stderr)
        return 1

    output = result.to_json(include_text=args.show_text)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as handle:
            handle.write(output + "\n")
        print(f"wrote {args.out}  (valid={result.valid}, ocr={'/'.join(result.ocr_methods)})")
    else:
        print(output)

    return 0 if result.valid else 2


if __name__ == "__main__":
    raise SystemExit(main())
