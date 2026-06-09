"""AWS Textract OCR backend.

Each page is rasterized to PNG and sent to the synchronous Textract
``DetectDocumentText`` API, which returns LINE blocks that are reassembled
into page text. The synchronous API takes one page-image per call, so this
path is simple and needs no S3 bucket.

For high-volume or many-page PDFs, the asynchronous API
(``StartDocumentTextDetection`` / ``GetDocumentTextDetection``) reads a PDF
straight from S3 in one job and is the better fit; that is a drop-in change to
this class's loop.

Credentials come from the standard AWS chain (env vars, shared config,
instance role). Nothing is read or stored here.

    pip install boto3   # and configure AWS credentials
"""

from __future__ import annotations

import fitz  # PyMuPDF

from .. import config
from .base import OcrBackend, OcrResult, PageText


class TextractOcr(OcrBackend):
    name = "textract"

    def __init__(self, region: str | None = None) -> None:
        import boto3  # lazy: only needed when this backend is selected

        self._client = boto3.client("textract", region_name=region or config.DEFAULT_AWS_REGION)

    def extract(self, pdf_path: str) -> OcrResult:
        result = OcrResult()
        zoom = config.OCR_RASTER_DPI / 72.0
        with fitz.open(pdf_path) as doc:
            for index, page in enumerate(doc, start=1):
                pixmap = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom))
                response = self._client.detect_document_text(
                    Document={"Bytes": pixmap.tobytes("png")}
                )
                lines = [
                    block["Text"]
                    for block in response.get("Blocks", [])
                    if block.get("BlockType") == "LINE"
                ]
                result.pages.append(PageText(index, "\n".join(lines), "textract"))
        return result
