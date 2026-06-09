"""Generate self-contained sample invoices so the repo runs with no external file.

Produces two PDFs:
  invoice_digital.pdf  - born-digital, carries a real text layer
  invoice_scanned.pdf  - the same invoice flattened to an image (no text layer),
                         which forces the OCR path

    python samples/generate_sample.py
"""

from __future__ import annotations

import os

import fitz  # PyMuPDF

HERE = os.path.dirname(os.path.abspath(__file__))

# Monospaced so the column padding below is also the visual alignment.
LINES = [
    "ACME Robotics Inc.",
    "1200 Industrial Parkway, Oakland, CA 94607",
    "billing@acmerobotics.example",
    "",
    "INVOICE",
    "",
    "Invoice Number: INV-2026-0042",
    "Invoice Date: 2026-06-09",
    "Due Date: 2026-07-09",
    "",
    "Bill To:",
    "Globex Corporation",
    "500 Innovation Drive, Austin, TX 78701",
    "",
    "Description                       Qty   Unit Price       Amount",
    "Industrial servo motor             10       45.00        450.00",
    "Aluminum chassis bracket            4       18.50         74.00",
    "Assembly labor (hours)             12       90.00       1080.00",
    "",
    "Subtotal:                                             $1,604.00",
    "Tax (8.5%):                                             $136.34",
    "Total Due:                                            $1,740.34",
    "",
    "Currency: USD",
    "Payment terms: Net 30",
]


def build_digital(path: str) -> None:
    doc = fitz.open()
    page = doc.new_page(width=612, height=792)  # US Letter
    x, y, leading = 56, 64, 22
    for line in LINES:
        page.insert_text((x, y), line, fontname="cour", fontsize=11, color=(0.1, 0.1, 0.1))
        y += leading
    doc.save(path)
    doc.close()


def build_scanned(digital_path: str, path: str) -> None:
    """Flatten the digital invoice to an image-only PDF (drops the text layer)."""
    src = fitz.open(digital_path)
    # Grayscale PNG: lossless (so OCR stays accurate) yet small for a text page.
    pixmap = src[0].get_pixmap(matrix=fitz.Matrix(200 / 72, 200 / 72), colorspace=fitz.csGRAY)
    src.close()

    png = pixmap.tobytes("png")
    out = fitz.open()
    page = out.new_page(width=pixmap.width, height=pixmap.height)
    page.insert_image(page.rect, stream=png)
    out.save(path, deflate=True)
    out.close()


def main() -> None:
    digital = os.path.join(HERE, "invoice_digital.pdf")
    scanned = os.path.join(HERE, "invoice_scanned.pdf")
    build_digital(digital)
    build_scanned(digital, scanned)
    print(f"wrote {digital}")
    print(f"wrote {scanned}")


if __name__ == "__main__":
    main()
