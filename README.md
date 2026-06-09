# pdf-extract

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![OCR](https://img.shields.io/badge/OCR-Tesseract%20%7C%20Textract-2EAD33)
![LLM](https://img.shields.io/badge/LLM-Anthropic%20%7C%20Bedrock-4f46e5)
![License](https://img.shields.io/badge/License-MIT-green)

Turn a PDF document into **validated, structured JSON**. Point it at a PDF and
it runs OCR, extracts the fields you care about, and validates the result
against a schema before handing it back.

The OCR step and the extraction step are each a pluggable backend, so the same
pipeline runs three ways:

- **Out of the box, no account, no key:** local OCR (text layer or Tesseract)
  plus a rule-based extractor.
- **With an LLM** for messy or varied layouts: Anthropic API, or Amazon Bedrock.
- **With AWS Textract** when you want managed cloud OCR.

![Architecture](docs/architecture.png)

## Why it is built this way

Document extraction is two hard problems stacked on each other: getting clean
text off the page, and turning that text into reliable fields. Coupling them to
one vendor makes the whole thing brittle. Here each half is a small interface
with interchangeable implementations, so you can start free and local, then
move the OCR or the extraction into the cloud one flag at a time without
touching the rest of the pipeline.

The output is always validated against a [Pydantic](https://docs.pydantic.dev)
schema, so a result either conforms or tells you exactly which field did not.

## Backends

| Step | Backend | Needs | Notes |
|------|---------|-------|-------|
| OCR | `local` (default) | Tesseract for scanned pages | Reads the text layer when present, OCRs only the pages that need it |
| OCR | `textract` | `boto3` + AWS credentials | Amazon Textract `DetectDocumentText` |
| Extract | `rules` (default) | nothing | Deterministic regex, key-free baseline |
| Extract | `anthropic` | `anthropic` + `ANTHROPIC_API_KEY` | Claude via the Anthropic API |
| Extract | `bedrock` | `boto3` + AWS credentials | A foundation model via the Bedrock `Converse` API (default: a Claude model id) |

The cloud SDKs are imported lazily, so the default path installs and runs
without `boto3` or `anthropic` configured.

## Setup

```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt

# only needed for scanned-page OCR on the local backend:
#   macOS:  brew install tesseract
#   Debian: apt-get install tesseract-ocr
```

## Run

```bash
# generate the bundled sample invoices (one digital, one scanned)
python samples/generate_sample.py

# default path: local OCR + rule-based extractor (no key, no cloud)
python -m app.main samples/invoice_scanned.pdf

# use an LLM for extraction
export ANTHROPIC_API_KEY=...
python -m app.main samples/invoice_scanned.pdf --extractor anthropic

# use AWS for both OCR and extraction
python -m app.main invoice.pdf --ocr textract --extractor bedrock --out result.json
```

Exit code is `0` when the result validates, `2` when it does not, `1` on error.

## Example output

`samples/invoice_scanned.pdf` is the invoice flattened to an image, so this run
goes through real Tesseract OCR, not a text layer. Abridged below; the full
file is at [`samples/example_output.json`](samples/example_output.json).

```json
{
  "page_count": 1,
  "ocr_backend": "local",
  "ocr_methods": ["tesseract-ocr"],
  "extractor": "rules",
  "data": {
    "invoice_number": "INV-2026-0042",
    "invoice_date": "2026-06-09",
    "due_date": "2026-07-09",
    "vendor_name": "ACME Robotics Inc.",
    "bill_to": "Globex Corporation",
    "line_items": [
      {"description": "Industrial servo motor", "quantity": 10.0, "unit_price": 45.0, "amount": 450.0},
      {"description": "Aluminum chassis bracket", "quantity": 4.0, "unit_price": 18.5, "amount": 74.0},
      {"description": "Assembly labor (hours)", "quantity": 12.0, "unit_price": 90.0, "amount": 1080.0}
    ],
    "subtotal": 1604.0,
    "tax": 136.34,
    "total": 1740.34,
    "currency": "USD"
  },
  "valid": true,
  "validation_errors": []
}
```

## Project layout

| File | Job |
|------|-----|
| `app/ocr/local.py` | text-layer detection + Tesseract OCR fallback |
| `app/ocr/textract.py` | AWS Textract adapter |
| `app/extractors/rules.py` | key-free regex invoice extractor |
| `app/extractors/anthropic_llm.py` | Anthropic API extractor |
| `app/extractors/bedrock.py` | Amazon Bedrock extractor |
| `app/schema.py` | the target schema (swap it to retarget the LLM extractors) |
| `app/pipeline.py` | OCR -> extract -> validate orchestration |
| `app/main.py` | the CLI |

## Targeting a different document

The example schema is an invoice. To extract something else (a receipt, a
purchase order, a form), edit the Pydantic model in `app/schema.py`. The LLM
extractors read the schema off the model, so they adapt with no other change.
The rule-based extractor is invoice-specific and would need its own rules.

## Design choices worth noticing

- **Two pluggable seams, not one monolith.** OCR and extraction are separate
  interfaces, so a project can mix local OCR with an LLM extractor, or Textract
  with the rule-based baseline, as cost and accuracy dictate.
- **OCR only when needed.** Born-digital pages are read from their text layer,
  which is exact and free; only image pages go through OCR.
- **Validation is part of the output.** Every result reports whether it matched
  the schema and lists the fields that did not, instead of returning hopeful
  JSON.
- **The free path is real.** The default local + rules run produces the example
  above end to end, so the repo works the moment it is cloned.
