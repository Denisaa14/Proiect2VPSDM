#!/usr/bin/env python3
"""Validate Member A's JSON files against tmr_datasheet_rev0.9_draft.schema.json and the source PDF."""

import json
import re
import sys
from pathlib import Path

import pymupdf  # replaces: import fitz
from jsonschema import Draft202012Validator


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().lower()


def validate_file(json_path: Path, schema: dict, pdf_dir: Path) -> list[str]:
    errors: list[str] = []
    data = json.loads(json_path.read_text(encoding="utf-8"))

    # 1. JSON Schema validation
    validator = Draft202012Validator(schema)
    for err in sorted(validator.iter_errors(data), key=lambda e: list(e.path)):
        loc = ".".join(str(p) for p in err.path) or "<root>"
        errors.append(f"[schema] {loc}: {err.message}")

    if errors:
        return errors

    # 2. Structural & referential checks
    page_count = data["page_count"]
    section_ids = {s["id"] for s in data["sections"]}

    for s in data["sections"]:
        if s["parent_id"] is not None and s["parent_id"] not in section_ids:
            errors.append(f"[tree] Section {s['id']} references unknown parent_id '{s['parent_id']}'")
        if not (1 <= s["page"] <= s["end_page"] <= page_count):
            errors.append(f"[page] Section {s['id']} has invalid page span {s['page']}..{s['end_page']}")

    # 3. Load PDF once and verify verbatim quotes on the cited page
    pdf_path = pdf_dir / data["file"]
    if not pdf_path.exists():
        errors.append(f"[pdf] Source PDF not found: {pdf_path}")
        return errors

    with pymupdf.open(pdf_path) as doc:  # replaces: fitz.open(pdf_path)
        if len(doc) != page_count:
            errors.append(f"[pdf] page_count={page_count}, but PDF has {len(doc)} pages")

        page_texts = {i + 1: _norm(doc[i].get_text("text")) for i in range(len(doc))}

    for chunk in data["chunks"]:
        cid = chunk["chunk_id"]
        if chunk["file"] != data["file"]:
            errors.append(f"[chunk {cid}] file mismatch: {chunk['file']} != {data['file']}")
        if chunk["page"] > page_count:
            errors.append(f"[chunk {cid}] page {chunk['page']} exceeds page_count {page_count}")
        if chunk["section"] is not None and chunk["section"] not in section_ids:
            errors.append(f"[chunk {cid}] unknown section '{chunk['section']}'")
        if chunk["char_count"] != len(chunk["text"]):
            errors.append(f"[chunk {cid}] char_count={chunk['char_count']} != len(text)={len(chunk['text'])}")

        src = chunk["source"]
        if src["page"] != chunk["page"] or src["section"] != chunk["section"]:
            errors.append(f"[chunk {cid}] source page/section does not match chunk metadata")

        scan_pages = {f["page"] for f in data.get("flags", []) if f.get("type") == "scan"}
        if chunk.get("origin") == "manual_transcription":
            if chunk["page"] not in scan_pages:
                errors.append(f"{cid}: manual_transcription only allowed on pages flagged 'scan'")
            if chunk.get("bbox") is not None:
                errors.append(f"{cid}: manual_transcription chunk must have bbox=null")
            continue  # scanned page has no PDF text layer to search
        if _norm(src["quote"]) not in page_texts.get(src["page"], ""):
            errors.append(f"[quote {cid}] quote not found on page {src['page']} of {data['file']}")

    return errors


def main() -> int:
    root = Path(__file__).resolve().parent
    schema = json.loads((root / "T02_The_PDF_Whisperer_student" / "T02_The_PDF_Whisperer_student" / "common" / "schema" / "t02_common.schema.json").read_text(encoding="utf-8"))
    pdf_dir = root / "T02_The_PDF_Whisperer_student" / "T02_The_PDF_Whisperer_student" / "inputs"
    gold_files = sorted((root / "gold").glob("*.json"))

    if not gold_files:
        print("No gold JSON files found.")
        return 1

    failed = 0
    for gf in gold_files:
        errs = validate_file(gf, schema, pdf_dir)
        if errs:
            failed += 1
            print(f"FAIL {gf.name}:")
            for e in errs:
                print(f"  - {e}")
        else:
            print(f"PASS {gf.name}")

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())