"""Extraction schemas.

Each schema is a Pydantic model plus the metadata needed to drive the LLM:
a human label, a tool description, and a focused system prompt. To add a new
business use case you write ONE model and register it in ``SCHEMAS`` — no other
file needs to change. That is the whole point of this project.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Optional, Type

from pydantic import BaseModel, Field


# --------------------------------------------------------------------------- #
# 1. Invoice
# --------------------------------------------------------------------------- #
class LineItem(BaseModel):
    description: str = Field(..., description="What the line item is for.")
    quantity: Optional[float] = Field(None, description="Units billed, if stated.")
    unit_price: Optional[float] = Field(None, description="Price per unit, if stated.")
    amount: Optional[float] = Field(None, description="Line total (quantity * unit_price).")


class Invoice(BaseModel):
    vendor_name: str = Field(..., description="The company that issued the invoice.")
    invoice_number: Optional[str] = Field(None, description="Invoice / document number.")
    date: Optional[str] = Field(None, description="Invoice date as written (ISO 8601 if unambiguous).")
    line_items: list[LineItem] = Field(default_factory=list, description="Billed items.")
    total_amount: Optional[float] = Field(None, description="Grand total including tax.")
    currency: Optional[str] = Field(None, description="ISO currency code, e.g. EUR, GBP, USD.")


# --------------------------------------------------------------------------- #
# 2. Job listing
# --------------------------------------------------------------------------- #
class EmploymentType(str, Enum):
    full_time = "full_time"
    part_time = "part_time"
    contract = "contract"
    internship = "internship"
    temporary = "temporary"
    unknown = "unknown"


class JobListing(BaseModel):
    title: str = Field(..., description="Job title.")
    company: Optional[str] = Field(None, description="Hiring company.")
    location: Optional[str] = Field(None, description="Location or 'Remote'.")
    employment_type: EmploymentType = Field(
        EmploymentType.unknown, description="Employment type; 'unknown' if not stated."
    )
    salary_min: Optional[float] = Field(None, description="Lower bound of salary, if stated.")
    salary_max: Optional[float] = Field(None, description="Upper bound of salary, if stated.")
    currency: Optional[str] = Field(None, description="Salary currency (ISO code).")
    requirements: list[str] = Field(
        default_factory=list, description="Key skills / requirements, one per item."
    )


# --------------------------------------------------------------------------- #
# 3. Email metadata
# --------------------------------------------------------------------------- #
class Intent(str, Enum):
    request = "request"
    question = "question"
    complaint = "complaint"
    sales = "sales"
    scheduling = "scheduling"
    notification = "notification"
    other = "other"


class Urgency(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"


class EmailMetadata(BaseModel):
    sender: Optional[str] = Field(None, description="Sender name or address, if present.")
    intent: Intent = Field(..., description="Primary intent of the email.")
    urgency: Urgency = Field(..., description="How urgent the email is.")
    summary: str = Field(..., description="One-sentence summary of the email.")
    required_actions: list[str] = Field(
        default_factory=list, description="Concrete actions the recipient must take."
    )


# --------------------------------------------------------------------------- #
# Registry
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class SchemaSpec:
    model: Type[BaseModel]
    label: str
    description: str  # becomes the LLM tool description
    system: str       # system prompt tuned for this extraction


_BASE_SYSTEM = (
    "You are a precise structured-data extraction engine. Extract ONLY facts "
    "present in the input. Never invent values. If a field is genuinely absent, "
    "omit it (or use the provided 'unknown' option). Do not add commentary."
)

SCHEMAS: dict[str, SchemaSpec] = {
    "invoice": SchemaSpec(
        model=Invoice,
        label="Invoice",
        description="Extract structured invoice data from raw invoice text.",
        system=_BASE_SYSTEM + " You are extracting the fields of an invoice.",
    ),
    "job_listing": SchemaSpec(
        model=JobListing,
        label="Job listing",
        description="Extract structured fields from a job advert / listing.",
        system=_BASE_SYSTEM + " You are parsing a job listing.",
    ),
    "email": SchemaSpec(
        model=EmailMetadata,
        label="Email metadata",
        description="Extract intent, urgency and required actions from an email.",
        system=_BASE_SYSTEM + " You are triaging an email.",
    ),
}


def list_schemas() -> dict[str, str]:
    """Map of schema id -> human label, for UIs and the API."""
    return {name: spec.label for name, spec in SCHEMAS.items()}
