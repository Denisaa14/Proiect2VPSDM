#!/usr/bin/env python3
"""CLI entrypoint for Member A's PDF section-tree and traceable-chunk extractor."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pymupdf

from .chunker import extract_chunks_and_flags
from .section_tree import (
    extract_sections,
    finalize_section_end_pages,
    get_table_bboxes,
)


def extract_pdf(pdf_path: Path) -> dict:
    with pymupdf.open(pdf_path) as doc:
        page_count = len(doc)
        table_bboxes_by_page = {
            i + 1: get_table_bboxes(doc[i]) for i in range(page_count)
        }
        sections, heading_lookup = extract_sections(doc, table_bboxes_by_page)
        chunks, flags = extract_chunks_and_flags(
            doc, pdf_path.name, heading_lookup, table_bboxes_by_page
        )
        finalize_section_end_pages(sections, chunks)

    return {
        "schema_version": "t02-common-v1",
        "file": pdf_path.name,
        "page_count": page_count,
        "coordinate_system": "pdf_points_top_left_original_page",
        "sections": sections,
        "chunks": chunks,
        "flags": flags,
        "conflicts": [],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract sections and chunks from a datasheet PDF.")
    parser.add_argument("pdf", type=Path, help="Path to input PDF")
    parser.add_argument("-o", "--output", type=Path, required=True, help="Path to output JSON")
    args = parser.parse_args()

    result = extract_pdf(args.pdf)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(
        f"Extracted {len(result['sections'])} sections, "
        f"{len(result['chunks'])} chunks, "
        f"{len(result['flags'])} flags -> {args.output}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())