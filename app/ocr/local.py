"""Local OCR backend.

Per page: if the PDF carries a real text layer (born-digital), read it
directly, which is exact, fast, and free. Otherwise rasterize the page and run
Tesseract. Reading the text layer when present avoids OCR'ing pages that do not
need it.

Needs the Tesseract binary on PATH for the OCR fallback:
    macOS:  brew install tesseract
    Debian: apt-get install tesseract-ocr
"""

from __future__ import annotations

import io

import fitz  # PyMuPDF
from PIL import Image

from .. import config
from .base import OcrBackend, OcrResult, PageText


class LocalOcr(OcrBackend):
    name = "local"

    def extract(self, pdf_path: str) -> OcrResult:
        result = OcrResult()
        with fitz.open(pdf_path) as doc:
            for index, page in enumerate(doc, start=1):
                layer = page.get_text("text").strip()
                if len(layer) >= config.TEXT_LAYER_MIN_CHARS:
                    result.pages.append(PageText(index, layer, "text-layer"))
                else:
                    text = self._ocr_page(page)
                    result.pages.append(PageText(index, text, "tesseract-ocr"))
        return result

    def _ocr_page(self, page: "fitz.Page") -> str:
        import pytesseract  # imported here so the text-layer path needs no OCR stack

        zoom = config.OCR_RASTER_DPI / 72.0
        pixmap = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom))
        image = Image.open(io.BytesIO(pixmap.tobytes("png")))
        return pytesseract.image_to_string(image, config=config.TESSERACT_CONFIG).strip()
