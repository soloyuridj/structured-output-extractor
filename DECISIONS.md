# DECISIONS.md

Why the system is built the way it is — the trade-offs, and the alternatives I
considered and rejected. This document exists because engineering maturity shows
up in *reasoning*, not just working code.

## 1. Guaranteeing schema: Claude forced tool-use vs. prompt-and-parse

**Decision:** force a single tool call (`tool_choice = {"type": "tool", ...}`)
whose `input_schema` is the target JSON schema.

**Alternatives considered:**
- *Prompt "return only JSON" + `json.loads`* — brittle; the model wraps output
  in prose or code fences often enough to matter in production.
- *Regex / string parsing* — a maintenance sink and never fully reliable.

Forcing the tool call makes structured output the *only* thing the model can
produce. It's the Claude-native equivalent of OpenAI's structured outputs, and
it keeps the design portable — see (2).

## 2. Provider abstraction, but only one implementation today

**Decision:** `extractor.py` depends on a small `SupportsExtract` protocol, not
on Anthropic directly. `ClaudeExtractor` is the only implementation shipped.

**Why:** it costs almost nothing now and means adding OpenAI/Gemini later is a
new class, not a rewrite. It also lets the tests inject a fake extractor, so the
whole validation pipeline is testable **with no API key and no network**.

**Trade-off:** a thin layer of indirection. Worth it for testability alone.

## 3. Validation belongs in the API boundary, not the caller

**Decision:** nothing leaves `extract()` un-validated. Pydantic
`model_validate` coerces types (`"99.99"` → `99.99`) and raises on missing
required fields; the API turns that into a `422` listing the exact fields that
failed.

**Why:** this is the demo-vs-product line. A caller integrating this into a
finance workflow needs a hard guarantee about the shape and types of what they
receive.

## 4. Log every failure to JSON Lines

**Decision:** validation failures append to `logs/failures.jsonl` (timestamp,
schema, error, raw model output, input preview).

**Why:** the failures *are* the roadmap for prompt improvement. Patterns in what
the model gets wrong tell you which field descriptions to sharpen. JSONL because
it's append-only, greppable, and trivially loadable into pandas later.

**Trade-off:** stores a 500-char input preview — acceptable for a portfolio;
in a regulated setting this would need a retention/PII policy.

## 5. Model choice: Haiku by default

**Decision:** default to `claude-haiku-4-5` and make it a one-line env override.

**Why:** extraction is a narrow, well-scoped task where a fast, cheap model
performs well. Cost and latency matter when you're billing per document.
Override to `claude-sonnet-5` for genuinely hard or ambiguous inputs.

## 6. Schema registry as the extension point

**Decision:** all schemas live in one `SCHEMAS` dict; the API, UI dropdown, and
sample loader are all driven by it.

**Why:** the product promise is "new business use case = one model." Centralising
the registry keeps that promise literally true and prevents schema logic from
leaking across the codebase.

## 7. Streamlit calls the extractor directly (not over HTTP)

**Decision:** the UI imports `app.extractor` rather than calling the FastAPI
endpoint.

**Why:** one process, one secret, trivial to deploy to a Hugging Face Space.
The FastAPI app still exists as the integration surface for other systems — the
two are independent front doors onto the same core.

## Known limitations / next steps

- No chunking for documents that exceed the context window (add a splitter).
- Single-shot extraction; no self-check / re-ask loop on low confidence.
- Failure log has no rotation or PII redaction yet.
- OpenAI provider is designed-for but not implemented.
