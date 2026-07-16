"""FastAPI surface.

    GET  /schemas          -> available extraction schemas
    POST /extract          -> {"schema": "...", "text": "..."} -> validated JSON
    POST /extract/file     -> multipart file upload + ?schema=...

Run:  uvicorn app.api:app --reload
Docs: http://localhost:8000/docs
"""
from __future__ import annotations

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from pydantic import BaseModel, ValidationError

from .extractor import extract
from .llm import ExtractionError
from .schemas import list_schemas

app = FastAPI(
    title="Structured Output Extractor",
    description="Validated JSON from messy text, every time. Powered by Claude.",
    version="0.1.0",
)


class ExtractRequest(BaseModel):
    schema_name: str
    text: str


@app.get("/schemas")
def get_schemas() -> dict[str, str]:
    return list_schemas()


def _run(text: str, schema_name: str) -> dict:
    try:
        result = extract(text, schema_name)
        return result.model_dump()
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except ValidationError as exc:
        # The model returned data that failed our schema — report exactly which fields.
        raise HTTPException(
            status_code=422,
            detail={"message": "Extraction failed validation.", "errors": exc.errors()},
        ) from exc
    except ExtractionError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


@app.post("/extract")
def post_extract(req: ExtractRequest) -> dict:
    return _run(req.text, req.schema_name)


@app.post("/extract/file")
async def post_extract_file(schema_name: str = Form(...), file: UploadFile = File(...)) -> dict:
    raw = await file.read()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise HTTPException(status_code=400, detail="File must be UTF-8 text.") from exc
    return _run(text, schema_name)
