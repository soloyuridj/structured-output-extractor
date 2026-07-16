"""Streamlit UI.

    streamlit run ui/streamlit_app.py

Calls the extractor module directly (no HTTP hop) so the demo works with just
an ANTHROPIC_API_KEY set — ideal for a Hugging Face Space deployment.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import streamlit as st

# Make `app` importable when Streamlit runs this file directly.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.extractor import extract  # noqa: E402
from app.llm import ExtractionError  # noqa: E402
from app.schemas import list_schemas  # noqa: E402
from pydantic import ValidationError  # noqa: E402

st.set_page_config(page_title="Structured Output Extractor", page_icon="🧩")

st.title("🧩 Structured Output Extractor")
st.caption("Messy text in → clean, validated JSON out. Powered by Claude.")

schemas = list_schemas()
schema_label = st.selectbox("Schema", options=list(schemas.values()))
schema_name = next(k for k, v in schemas.items() if v == schema_label)

# Optional sample loader.
sample_path = Path(__file__).resolve().parent.parent / "samples" / f"{schema_name}.txt"
default_text = sample_path.read_text(encoding="utf-8") if sample_path.exists() else ""

text = st.text_area("Input text", value=default_text, height=260,
                    placeholder="Paste an invoice, job listing, email…")

if st.button("Extract", type="primary"):
    if not text.strip():
        st.warning("Paste some text first.")
    else:
        with st.spinner("Extracting…"):
            try:
                result = extract(text, schema_name)
            except ValidationError as exc:
                st.error("The model's output failed validation:")
                st.json(exc.errors())
            except ExtractionError as exc:
                st.error(str(exc))
            except Exception as exc:  # noqa: BLE001
                st.error(f"Unexpected error: {exc}")
            else:
                st.success("Validated ✓")
                st.json(result.model_dump())
                st.download_button(
                    "Download JSON",
                    data=json.dumps(result.model_dump(), indent=2, ensure_ascii=False),
                    file_name=f"{schema_name}.json",
                    mime="application/json",
                )
