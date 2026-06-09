"""The target structure for extraction.

The example schema is an invoice, the canonical document-intelligence task. To
extract a different document type, replace this model: the LLM extractors read
the schema straight off the Pydantic model, so they adapt with no other change.
The rule-based extractor is invoice-specific by nature and would need its own
rules for a new document type.
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class LineItem(BaseModel):
    description: str = Field(description="What was billed")
    quantity: float | None = Field(default=None, description="Units billed")
    unit_price: float | None = Field(default=None, description="Price per unit")
    amount: float | None = Field(default=None, description="Line total")


class Invoice(BaseModel):
    invoice_number: str | None = Field(default=None, description="Invoice identifier")
    invoice_date: str | None = Field(default=None, description="Issue date, ISO 8601 if possible")
    due_date: str | None = Field(default=None, description="Payment due date")
    vendor_name: str | None = Field(default=None, description="Who issued the invoice")
    bill_to: str | None = Field(default=None, description="Who the invoice is addressed to")
    line_items: list[LineItem] = Field(default_factory=list, description="Billed lines")
    subtotal: float | None = Field(default=None, description="Sum before tax")
    tax: float | None = Field(default=None, description="Tax amount")
    total: float | None = Field(default=None, description="Amount due")
    currency: str | None = Field(default=None, description="ISO 4217 code, e.g. USD")


# The schema the pipeline targets. Swap this to retarget the LLM extractors.
TARGET_MODEL: type[BaseModel] = Invoice
