# Structured Output Extractor — Build Plan

Turn messy, unstructured text (invoices, job listings, emails) into clean,
**validated** JSON — reliably, every time. Portfolio project #2 from the
"10 AI Projects That Will Get You Hired" guide.

Provider: **Anthropic Claude** (tool-use forced schema). Language: English.

## Plan

- [x] Project scaffold (`app/`, `ui/`, `tests/`, `samples/`)
- [x] Config layer (env-driven, `app/config.py`)
- [x] Pydantic schemas: Invoice, JobListing, EmailMetadata (`app/schemas.py`)
- [x] LLM layer — Claude forced tool-use for guaranteed schema (`app/llm.py`)
- [x] Orchestration: validate + coerce + log failures (`app/extractor.py`)
- [x] FastAPI: `POST /extract`, file upload, `GET /schemas` (`app/api.py`)
- [x] Streamlit UI: text area, schema dropdown, JSON viewer (`ui/streamlit_app.py`)
- [x] Sample inputs for each schema (`samples/`)
- [x] Tests (no live API calls, fake extractor) (`tests/`)
- [x] README + DECISIONS.md + requirements + .env.example
- [ ] Add ANTHROPIC_API_KEY and run end-to-end
- [x] Deploy prep for Hugging Face Spaces (README frontmatter + DEPLOY_HF.md)
- [ ] Create the Space, add secret, `git push space main` (see DEPLOY_HF.md)
- [x] Security: secret-scanning pre-commit hook + audit (no keys exposed)
- [ ] Create GitHub repo and `git push -u origin main` (see GITHUB.md)
- [ ] Record 2-min Loom walkthrough

## Review

Core build complete. See DECISIONS.md for the "why" behind each choice.
The single differentiator vs a demo: nothing leaves the API un-validated —
Pydantic coerces types and rejects malformed extractions, and every failure
is logged to `logs/failures.jsonl` to improve prompts over time.
