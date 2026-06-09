"""Rule-based invoice extractor.

Deterministic regex and layout heuristics. No API key, no network: this is the
default so the pipeline runs end-to-end out of the box, and it doubles as a
baseline to compare the LLM extractors against. It is best-effort and tuned for
common invoice layouts; messy or unusual documents are where an LLM extractor
is the better tool than fixed rules.
"""

from __future__ import annotations

import re
from typing import Any

from pydantic import BaseModel

from .base import Extractor

_DECIMAL = r"\d[\d,]*\.\d{2}"  # a money value that definitely has cents
# A labelled amount must have cents or a currency sign, so a label does not
# latch onto a bare integer nearby (an item count, a percentage rate, ...).
_AMOUNT = r"\$?\s?\d[\d,]*\.\d{2}|\$\s?\d[\d,]*"
_CURRENCY_SIGNS = {"$": "USD", "€": "EUR", "£": "GBP", "¥": "JPY"}


def _to_float(token: str) -> float | None:
    cleaned = token.replace("$", "").replace(",", "").replace(" ", "")
    try:
        return float(cleaned)
    except ValueError:
        return None


def _first(pattern: str, text: str) -> str | None:
    match = re.search(pattern, text, re.IGNORECASE)
    return match.group(1).strip() if match else None


def _amount_for(label: str, text: str) -> float | None:
    # Match "<label> ... <amount>" on a single line (handles "Total:", "Total Due").
    # The gap is non-digit only, so the label cannot skip past an unrelated number.
    match = re.search(rf"{label}[^\n\d]*?({_AMOUNT})", text, re.IGNORECASE)
    return _to_float(match.group(1)) if match else None


class RuleBasedExtractor(Extractor):
    name = "rules"

    def extract(self, text: str, model: type[BaseModel]) -> dict[str, Any]:
        data: dict[str, Any] = {
            "invoice_number": _first(r"invoice\s*(?:number|no\.?|#)\s*[:#]?\s*([A-Za-z0-9\-/]+)", text),
            "invoice_date": _first(r"invoice\s*date\s*[:#]?\s*([0-9]{4}-[0-9]{2}-[0-9]{2}|[A-Za-z0-9 ,/.\-]{6,20})", text),
            "due_date": _first(r"due\s*date\s*[:#]?\s*([0-9]{4}-[0-9]{2}-[0-9]{2}|[A-Za-z0-9 ,/.\-]{6,20})", text),
            "vendor_name": self._vendor(text),
            "bill_to": self._bill_to(text),
            "subtotal": _amount_for(r"\bsubtotal\b", text),
            "tax": _amount_for(r"\btax\b(?:\s*\([^)]*\))?", text),
            "total": _amount_for(r"\btotal\b(?:\s*due)?", text),
            "currency": self._currency(text),
            "line_items": self._line_items(text),
        }
        return data

    @staticmethod
    def _vendor(text: str) -> str | None:
        for line in text.splitlines():
            line = line.strip()
            # Skip only the bare "INVOICE" title, not a vendor whose name
            # legitimately contains the word.
            if line and line.lower().strip(" #:") != "invoice":
                return line
        return None

    @staticmethod
    def _bill_to(text: str) -> str | None:
        match = re.search(r"bill\s*to\s*[:#]?\s*\n?\s*(.+)", text, re.IGNORECASE)
        return match.group(1).strip() if match else None

    @staticmethod
    def _currency(text: str) -> str | None:
        explicit = re.search(r"\b(USD|EUR|GBP|JPY|CAD|AUD)\b", text)
        if explicit:
            return explicit.group(1)
        for sign, code in _CURRENCY_SIGNS.items():
            if sign in text:
                return code
        return None

    @staticmethod
    def _line_items(text: str) -> list[dict[str, Any]]:
        items: list[dict[str, Any]] = []
        # Anchored on the right: a row ends with "<qty:int> <unit:money> <amount:money>".
        # The three trailing numeric columns are the reliable signal even when OCR
        # collapses the column gaps to single spaces, so the description is whatever
        # precedes them.
        row = re.compile(rf"^(?P<desc>.+?)\s+(?P<qty>\d[\d,]*)\s+(?P<unit>{_DECIMAL})\s+(?P<amt>{_DECIMAL})$")
        skip = {"description", "item", "items", "subtotal", "tax", "total", "total due"}
        for line in text.splitlines():
            match = row.match(line.strip())
            if not match:
                continue
            desc = match.group("desc").strip()
            if desc.lower() in skip:
                continue
            items.append(
                {
                    "description": desc,
                    "quantity": _to_float(match.group("qty")),
                    "unit_price": _to_float(match.group("unit")),
                    "amount": _to_float(match.group("amt")),
                }
            )
        return items
