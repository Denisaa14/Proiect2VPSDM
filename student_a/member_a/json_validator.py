#!/usr/bin/env python3
"""Validate Member A's JSON files against t02_common.schema.json and the source PDF."""

import json
import re
import sys
from pathlib import Path

import pymupdf
from jsonschema import Draft202012Validator

LEAKED_CHROME_RE = re.compile(
    r"^(?:"
    r"-\s*\d+\s*-|"
    r"page\s+\d+(?:\s+of\s+\d+)?|"
    r"\d+\s*/\s*\d+|"
    r".*\|\s*rev\b.*|"
    r".*project\s+confidential.*"
    r")$",
    re.IGNORECASE,
)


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

    with pymupdf.open(pdf_path) as doc:
        if len(doc) != page_count:
            errors.append(f"[pdf] page_count={page_count}, but PDF has {len(doc)} pages")

        page_texts = {i + 1: _norm(doc[i].get_text("text")) for i in range(len(doc))}

    scan_pages = {f["page"] for f in data.get("flags", []) if f.get("type") == "scan"}

    for chunk in data["chunks"]:
        cid = chunk.get("chunk_id", "<missing>")
        c_page = chunk.get("page")
        c_section = chunk.get("section")
        c_text = chunk.get("text", "")

        if chunk.get("file") != data["file"]:
            errors.append(f"[chunk {cid}] file mismatch: {chunk.get('file')} != {data['file']}")
        if not isinstance(c_page, int) or isinstance(c_page, bool) or not (1 <= c_page <= page_count):
            errors.append(f"[chunk {cid}] page {c_page} out of range 1..{page_count}")
        if not c_section or c_section not in section_ids:
            errors.append(f"[chunk {cid}] missing or unknown section '{c_section}'")
        if chunk.get("char_count") != len(c_text):
            errors.append(f"[chunk {cid}] char_count={chunk.get('char_count')} != len(text)={len(c_text)}")
        if isinstance(c_text, str) and LEAKED_CHROME_RE.match(re.sub(r"\s+", " ", c_text).strip()):
            errors.append(f"[header/footer {cid}] leaked page header/footer: '{c_text}'")

        src = chunk.get("source") or {}
        if src.get("page") != c_page or src.get("section") != c_section:
            errors.append(f"[chunk {cid}] source page/section does not match chunk metadata")

        if chunk.get("origin") == "manual_transcription":
            if c_page not in scan_pages:
                errors.append(f"[transcription {cid}] manual_transcription only allowed on pages flagged 'scan'")
            if chunk.get("bbox") is not None:
                errors.append(f"[transcription {cid}] manual_transcription chunk must have bbox=null")
            continue

        quote = src.get("quote", "")
        if isinstance(c_page, int) and _norm(quote) not in page_texts.get(src.get("page"), ""):
            errors.append(f"[quote {cid}] quote not found on page {src.get('page')} of {data['file']}")

    return errors


def main() -> int:
    member_a_dir = Path(__file__).resolve().parent
    repo_root = member_a_dir.parent.parent
    schema = json.loads((member_a_dir / "t02_common.schema.json").read_text(encoding="utf-8"))
    pdf_dir = repo_root / "shared" / "handouts" / "inputs"
    gold_files = sorted((member_a_dir / "gold").glob("*.json"))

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