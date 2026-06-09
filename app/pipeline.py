"""Glue: PDF -> OCR -> extractor -> validated structured record."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from typing import Any

from pydantic import BaseModel, ValidationError

from . import ocr as ocr_backends
from . import extractors as extractor_backends


@dataclass
class ExtractionResult:
    source_pdf: str
    page_count: int
    ocr_backend: str
    ocr_methods: list[str]
    extractor: str
    data: dict[str, Any]  # the validated (or best-effort) record
    valid: bool
    validation_errors: list[str] = field(default_factory=list)
    ocr_text: str = ""

    def to_json(self, include_text: bool = False) -> str:
        payload = asdict(self)
        if not include_text:
            payload.pop("ocr_text", None)
        return json.dumps(payload, indent=2, ensure_ascii=False)


def run(pdf_path: str, ocr: str = "local", extractor: str = "rules") -> ExtractionResult:
    """Run the full pipeline and validate the result against the target schema."""
    from .schema import TARGET_MODEL

    ocr_backend = ocr_backends.get_backend(ocr)
    ocr_result = ocr_backend.extract(pdf_path)

    extractor_backend = extractor_backends.get_extractor(extractor)
    raw = extractor_backend.extract(ocr_result.text, TARGET_MODEL)

    valid, errors, data = _validate(raw, TARGET_MODEL)

    return ExtractionResult(
        source_pdf=pdf_path,
        page_count=len(ocr_result.pages),
        ocr_backend=ocr_backend.name,
        ocr_methods=ocr_result.methods,
        extractor=extractor_backend.name,
        data=data,
        valid=valid,
        validation_errors=errors,
        ocr_text=ocr_result.text,
    )


def _validate(raw: dict[str, Any], model: type[BaseModel]) -> tuple[bool, list[str], dict[str, Any]]:
    """Validate against the schema. On failure keep the raw record and report why."""
    try:
        parsed = model.model_validate(raw)
        return True, [], parsed.model_dump()
    except ValidationError as exc:
        errors = [f"{'.'.join(str(p) for p in e['loc'])}: {e['msg']}" for e in exc.errors()]
        return False, errors, raw
