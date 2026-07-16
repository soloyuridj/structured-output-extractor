---
title: Structured Output Extractor
emoji: 🧩
colorFrom: indigo
colorTo: purple
sdk: streamlit
sdk_version: 1.39.0
app_file: ui/streamlit_app.py
pinned: false
---

# 🧩 Structured Output Extractor

Turn messy, unstructured text — invoices, job listings, emails — into **clean,
validated JSON**, reliably, every time. You define the schema; the system uses
an LLM to extract exactly those fields and **validates every result with
Pydantic before it leaves the API**.

That validation step is the whole point: it's the difference between a demo and
something you'd actually run inside a business.

Powered by **Anthropic Claude** (forced tool-use for guaranteed schema
adherence).

---

## Why this exists

Every team has unstructured text that should be structured data: finance has
invoices, HR has CVs and job posts, support has inbound emails. This project is
built so a new use case is **one Pydantic model away** — write the model,
register it, done. Ships with three schemas out of the box:

| Schema | Extracts |
|---|---|
| `invoice` | vendor, number, date, line items, total, currency |
| `job_listing` | title, company, location, employment type, salary range, requirements |
| `email` | sender, intent, urgency, summary, required actions |

## How it works

```
text ──▶ Claude (forced to call "record_extraction" tool
                 whose input_schema = your JSON schema)
     ──▶ raw dict ──▶ Pydantic validate + coerce ──▶ JSON  ✓
                                    │
                                    └─ on failure ▶ logs/failures.jsonl
```

Forcing a tool call means the model *cannot* answer with prose — it must return
arguments shaped like the schema. Pydantic then coerces types (e.g. `"99.99"` →
`99.99`) and rejects anything malformed. Failures are logged so you can improve
prompts over time.

## Quickstart

```bash
# 1. Install
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 2. Configure
cp .env.example .env        # then add your ANTHROPIC_API_KEY

# 3a. Run the UI
streamlit run ui/streamlit_app.py

# 3b. …or the API
uvicorn app.api:app --reload      # docs at http://localhost:8000/docs
```

### API examples

```bash
curl localhost:8000/schemas

curl -X POST localhost:8000/extract \
  -H 'Content-Type: application/json' \
  -d '{"schema_name":"email","text":"URGENT: wrong items in shipment, need replacement by Thursday"}'
```

## Tests

```bash
pytest        # runs offline — no API key needed (uses a fake extractor)
```

## Security

`.env` is git-ignored; only `.env.example` (placeholder) is committed. A
pre-commit hook blocks any commit containing a real API key or a `.env` file —
enable it after cloning with:

```bash
git config core.hooksPath .githooks
```

## Add a new schema (30 seconds)

1. Add a `BaseModel` in `app/schemas.py`.
2. Register it in the `SCHEMAS` dict with a label, tool description, and system prompt.

No other file changes. The API, the UI dropdown, and the sample loader pick it
up automatically.

## Project layout

```
app/
  config.py      env-driven settings
  schemas.py     Pydantic models + registry  ← extend here
  llm.py         Claude tool-use extraction
  extractor.py   validate + coerce + log failures
  api.py         FastAPI
ui/
  streamlit_app.py
tests/           offline tests
samples/         example inputs per schema
```

## Deploy

- **UI** → Hugging Face Spaces (Streamlit). Add `ANTHROPIC_API_KEY` as a secret.
- **API** → Railway / Render. Start command: `uvicorn app.api:app --host 0.0.0.0 --port $PORT`.

See [`DECISIONS.md`](DECISIONS.md) for the engineering rationale behind each choice.
