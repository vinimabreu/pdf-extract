"""Shared types and helpers for OCR backends."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class PageText:
    """Text recovered from one page, plus how it was recovered."""

    number: int  # 1-based page number
    text: str
    method: str  # "text-layer", "tesseract-ocr", "textract", ...


@dataclass
class OcrResult:
    """The text of a whole document, page by page."""

    pages: list[PageText] = field(default_factory=list)

    @property
    def text(self) -> str:
        """All pages joined, separated by form feeds (one per page break)."""
        return "\f".join(p.text for p in self.pages)

    @property
    def methods(self) -> list[str]:
        """The distinct recovery methods used, in order of first appearance."""
        seen: list[str] = []
        for p in self.pages:
            if p.method not in seen:
                seen.append(p.method)
        return seen


class OcrBackend:
    """Interface every OCR backend implements."""

    name: str = "base"

    def extract(self, pdf_path: str) -> OcrResult:  # pragma: no cover - interface
        raise NotImplementedError
