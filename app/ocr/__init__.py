"""OCR backends: turn a PDF into plain text, page by page."""

from .base import OcrBackend, OcrResult, PageText

__all__ = ["OcrBackend", "OcrResult", "PageText", "get_backend"]


def get_backend(name: str) -> OcrBackend:
    """Resolve an OCR backend by name. Cloud SDKs are imported lazily."""
    if name == "local":
        from .local import LocalOcr

        return LocalOcr()
    if name == "textract":
        from .textract import TextractOcr

        return TextractOcr()
    raise ValueError(f"unknown OCR backend: {name!r} (expected 'local' or 'textract')")
