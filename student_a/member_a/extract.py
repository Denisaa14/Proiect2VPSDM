#!/usr/bin/env python3
"""CLI entrypoint for Member A's PDF section-tree and traceable-chunk extractor."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import pymupdf

from member_a.chunker import extract_chunks_and_flags
from member_a.section_tree import (
    extract_sections,
    finalize_section_end_pages,
    find_repeating_margin_lines,
    get_table_bboxes,
)


def _resolve_parent(sec_id: str, seen_ids: set[str]) -> str | None:
    parts = sec_id.split(".")
    while len(parts) > 1:
        parts.pop()
        candidate = ".".join(parts)
        if candidate in seen_ids:
            return candidate
    return None


def _section_sort_key(sec: dict[str, Any]) -> tuple[int, int, list[int], str]:
    sec_id = str(sec["id"])
    page = int(sec["page"])
    if sec_id == "rev":
        return (page, 0, [], sec_id)
    parts = sec_id.split(".")
    if all(p.isdigit() for p in parts):
        return (page, 1, [int(p) for p in parts], sec_id)
    return (page, 2, [], sec_id)


def _apply_manual_transcriptions(
    pdf_name: str,
    sections: list[dict[str, Any]],
    chunks: list[dict[str, Any]],
    flags: list[dict[str, Any]],
    conflicts: list[dict[str, Any]],
    transcriptions_dir: Path | None,
) -> None:
    """Merge matching manual-transcription sidecars onto pages flagged as 'scan'."""
    if transcriptions_dir is None or not transcriptions_dir.exists():
        return

    scan_pages = {f["page"] for f in flags if f.get("type") == "scan"}
    if not scan_pages:
        return

    seen_section_ids = {s["id"] for s in sections}
    added_any = False

    for t_file in sorted(transcriptions_dir.glob("*.json")):
        data = json.loads(t_file.read_text(encoding="utf-8"))
        if data.get("file") != pdf_name:
            continue
        page_num = data.get("page")
        if page_num not in scan_pages:
            continue

        origin = data.get("origin", "manual_transcription")
        added_any = True

        # 1. Merge transcribed sections
        for sec in data.get("sections", []):
            if sec["id"] not in seen_section_ids:
                sec_copy = dict(sec)
                sec_copy.setdefault("bbox", None)
                sec_copy["origin"] = origin
                sections.append(sec_copy)
                seen_section_ids.add(sec["id"])

        # 2. Merge transcribed chunks (auto-computing char_count and source)
        for c in data.get("chunks", []):
            text = c["text"].strip()
            if not text:
                continue
            chunks.append(
                {
                    "chunk_id": "TMP",
                    "file": pdf_name,
                    "page": page_num,
                    "section": c["section"],
                    "kind": c.get("kind", "prose"),
                    "text": text,
                    "char_count": len(text),
                    "bbox": None,
                    "origin": origin,
                    "source": {
                        "file": pdf_name,
                        "page": page_num,
                        "line": None,
                        "section": c["section"],
                        "quote": text,
                    },
                }
            )

        # 3. Mark the scan flag as handled and append any extra flags/conflicts
        for fl in flags:
            if fl.get("page") == page_num and fl.get("type") == "scan":
                if "handled_by:" not in fl.get("detail", ""):
                    fl["detail"] = f"{fl['detail']} (handled_by: {origin} via {t_file.name})"

        flags.extend(data.get("flags", []))
        conflicts.extend(data.get("conflicts", []))

    if not added_any:
        return

    # Re-sort sections, re-link parent_id (e.g. 5.9 and 5.10 -> parent "5"), and update parent end_page
    sections.sort(key=_section_sort_key)
    all_ids = {s["id"] for s in sections}
    by_id = {s["id"]: s for s in sections}
    for sec in sections:
        if sec.get("parent_id") is None:
            sec["parent_id"] = _resolve_parent(sec["id"], all_ids)
    for sec in sections:
        pid = sec.get("parent_id")
        if pid and pid in by_id:
            by_id[pid]["end_page"] = max(by_id[pid]["end_page"], sec["end_page"])

    # Keep chunks ordered by page (preserving within-page order) and renumber C-001..C-NNN
    chunks.sort(key=lambda c: c["page"])
    for idx, chunk in enumerate(chunks, start=1):
        chunk["chunk_id"] = f"C-{idx:03d}"


def extract_pdf(pdf_path: Path, transcriptions_dir: Path | None = None) -> dict[str, Any]:
    with pymupdf.open(pdf_path) as doc:
        page_count = len(doc)
        repeating_margins = find_repeating_margin_lines(doc)
        table_bboxes_by_page = {
            i + 1: get_table_bboxes(doc[i]) for i in range(page_count)
        }
        sections, heading_lookup = extract_sections(doc, table_bboxes_by_page, repeating_margins)
        chunks, flags = extract_chunks_and_flags(doc, pdf_path.name, heading_lookup, table_bboxes_by_page, repeating_margins)

    conflicts: list[dict[str, Any]] = []
    _apply_manual_transcriptions(
        pdf_path.name, sections, chunks, flags, conflicts, transcriptions_dir
    )
    finalize_section_end_pages(sections, chunks, table_bboxes_by_page, flags)

    # Ensure parent end_page still covers children after finalize_section_end_pages
    by_id = {s["id"]: s for s in sections}
    for sec in sections:
        pid = sec.get("parent_id")
        if pid and pid in by_id:
            by_id[pid]["end_page"] = max(by_id[pid]["end_page"], sec["end_page"])

    return {
        "schema_version": "t02-common-v1",
        "file": pdf_path.name,
        "page_count": page_count,
        "coordinate_system": "pdf_points_top_left_original_page",
        "sections": sections,
        "chunks": chunks,
        "flags": flags,
        "conflicts": conflicts,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract sections and chunks from a datasheet PDF.")
    parser.add_argument("pdf", type=Path, help="Path to input PDF")
    parser.add_argument("-o", "--output", type=Path, required=True, help="Path to output JSON")
    parser.add_argument(
        "--split-dir",
        type=Path,
        default=None,
        help="Optional directory to also write sections.json and chunks.jsonl",
    )
    parser.add_argument(
        "--transcriptions-dir",
        type=Path,
        default=None,
        help="Optional directory containing manual transcription JSON sidecars for scanned pages",
    )
    args = parser.parse_args()

    result = extract_pdf(args.pdf, transcriptions_dir=args.transcriptions_dir)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    if args.split_dir is not None:
        args.split_dir.mkdir(parents=True, exist_ok=True)
        (args.split_dir / "sections.json").write_text(
            json.dumps(
                {
                    "file": result["file"],
                    "page_count": result["page_count"],
                    "sections": result["sections"],
                    "flags": result["flags"],
                },
                indent=2,
                ensure_ascii=False,
            )
            + "\n",
            encoding="utf-8",
        )
        with (args.split_dir / "chunks.jsonl").open("w", encoding="utf-8") as f:
            for chunk in result["chunks"]:
                f.write(json.dumps(chunk, ensure_ascii=False) + "\n")

    print(
        f"Extracted {len(result['sections'])} sections, "
        f"{len(result['chunks'])} chunks, "
        f"{len(result['flags'])} flags -> {args.output}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())