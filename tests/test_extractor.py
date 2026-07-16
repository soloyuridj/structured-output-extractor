"""Tests that run with NO network / API key.

We inject a fake extractor that returns a canned dict, so we can prove the
important behaviour — validation, coercion, failure logging, and error paths —
deterministically and for free.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest
from pydantic import ValidationError

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.extractor import extract  # noqa: E402
from app.schemas import EmploymentType, Invoice  # noqa: E402


class FakeExtractor:
    def __init__(self, payload):
        self.payload = payload

    def extract(self, **_kwargs):
        return self.payload


def test_invoice_happy_path():
    payload = {
        "vendor_name": "Acme Ltd",
        "invoice_number": "INV-42",
        "total_amount": 120.5,
        "currency": "EUR",
        "line_items": [{"description": "Widget", "quantity": 2, "unit_price": 60.25}],
    }
    result = extract("...", "invoice", extractor=FakeExtractor(payload))
    assert isinstance(result, Invoice)
    assert result.vendor_name == "Acme Ltd"
    assert result.line_items[0].quantity == 2


def test_type_coercion():
    # Model returns numbers as strings; Pydantic must coerce them.
    payload = {"vendor_name": "Acme", "total_amount": "99.99"}
    result = extract("...", "invoice", extractor=FakeExtractor(payload))
    assert result.total_amount == pytest.approx(99.99)


def test_enum_default_for_job_listing():
    payload = {"title": "Engineer"}  # employment_type omitted
    result = extract("...", "job_listing", extractor=FakeExtractor(payload))
    assert result.employment_type == EmploymentType.unknown


def test_validation_error_logs_failure(tmp_path, monkeypatch):
    monkeypatch.setattr("app.extractor.settings",
                        type("S", (), {"failure_log": str(tmp_path / "f.jsonl")})())
    bad = {"invoice_number": "INV-1"}  # missing required vendor_name
    with pytest.raises(ValidationError):
        extract("...", "invoice", extractor=FakeExtractor(bad))
    assert (tmp_path / "f.jsonl").exists()


def test_unknown_schema():
    with pytest.raises(KeyError):
        extract("...", "nope", extractor=FakeExtractor({}))


def test_empty_text():
    with pytest.raises(ValueError):
        extract("   ", "invoice", extractor=FakeExtractor({}))
