"""Extract traceable text chunks and non-standard page flags using PyMuPDF."""

from __future__ import annotations

import re
from typing import Any

import pymupdf

from .section_tree import (
    is_header_or_footer,
    is_in_table,
    line_text_and_style,
    round_bbox,
)

CAPTION_RE = re.compile(r"^(?:Table|Figure)\s+\d+(?:[-.]\d+)*\b", re.IGNORECASE)
NOTE_START_RE = re.compile(r"^(?:Application\s+note|Note\b)", re.IGNORECASE)
LIST_RE = re.compile(r"^(?:[-•*]|\d+\))\s+")


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().lower()


def _union_bbox(bboxes: list[list[float]]) -> list[float]:
    return [
        round(min(b[0] for b in bboxes), 2),
        round(min(b[1] for b in bboxes), 2),
        round(max(b[2] for b in bboxes), 2),
        round(max(b[3] for b in bboxes), 2),
    ]


def _classify_kind(text: str, in_note_context: bool) -> tuple[str, bool]:
    if CAPTION_RE.match(text):
        return "caption", False
    if NOTE_START_RE.match(text):
        return "note", True
    if LIST_RE.match(text):
        return "list", in_note_context
    if in_note_context:
        return "note", True
    return "prose", False


def _detect_page_flags(page: pymupdf.Page, page_num: int, portrait_chars: int) -> list[dict[str, Any]]:
    """Flag pages with rotated text, rotated tables, or image-only scans."""
    flags: list[dict[str, Any]] = []
    rotated_chars = 0

    for block in page.get_text("dict").get("blocks", []):
        if block.get("type") != 0:
            continue
        for line in block.get("lines", []):
            dx, dy = line.get("dir", (1.0, 0.0))
            if abs(dy) > 0.5:
                txt, _, _ = line_text_and_style(line)
                rotated_chars += len(txt)

    images = page.get_images(full=True)
    is_landscape = page.rect.width > page.rect.height

    if rotated_chars >= 15 or (portrait_chars < 30 and is_landscape):
        flags.append(
            {
                "page": page_num,
                "section": None,
                "type": "rotated_table",
                "detail": (
                    f"Page {page_num} contains rotated/landscape content "
                    f"(portrait_chars={portrait_chars}, rotated_chars={rotated_chars})."
                ),
            }
        )
    elif portrait_chars < 30 and images:
        flags.append(
            {
                "page": page_num,
                "section": None,
                "type": "scan",
                "detail": f"Page {page_num} has no usable text layer ({len(images)} image(s)); OCR or manual review required.",
            }
        )
    elif portrait_chars < 30:
        flags.append(
            {
                "page": page_num,
                "section": None,
                "type": "rotated_table",
                "detail": f"Page {page_num} has almost no standard portrait text (portrait_chars={portrait_chars}); inspect layout/rotation.",
            }
        )

    return flags


def extract_chunks_and_flags(
    doc: pymupdf.Document,
    file_name: str,
    heading_lookup: dict[tuple[int, tuple[float, ...]], str],
    table_bboxes_by_page: dict[int, list[list[float]]],
    repeating_margins: set[str] | None = None,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Walk every page in reading order and emit schema-valid chunks and flags."""
    chunks: list[dict[str, Any]] = []
    flags: list[dict[str, Any]] = []
    current_section: str | None = None
    in_note_context = False
    chunk_counter = 1

    for page_idx, page in enumerate(doc):
        page_num = page_idx + 1
        page_h = float(page.rect.height)
        tables = table_bboxes_by_page.get(page_num, [])
        page_norm_text = _norm(page.get_text("text"))
        portrait_chars = 0

        blocks = [
            b for b in page.get_text("dict").get("blocks", []) if b.get("type") == 0
        ]
        # Sort blocks top-to-bottom, then left-to-right
        blocks.sort(key=lambda b: (round(b["bbox"][1], 1), round(b["bbox"][0], 1)))

        for block in blocks:
            buf_lines: list[str] = []
            buf_bboxes: list[list[float]] = []

            def flush_buffer() -> None:
                nonlocal chunk_counter, in_note_context
                if not buf_lines:
                    return
                text = re.sub(r"\s+", " ", " ".join(buf_lines)).strip()
                if len(text) < 3:
                    buf_lines.clear()
                    buf_bboxes.clear()
                    return

                # Skip front-matter title/version chrome before Section 1
                if current_section is None:
                    buf_lines.clear()
                    buf_bboxes.clear()
                    return

                # Verify quote survives normalization against raw page text
                if _norm(text) not in page_norm_text:
                    buf_lines.clear()
                    buf_bboxes.clear()
                    return

                kind, in_note_context = _classify_kind(text, in_note_context)
                chunk_id = f"C-{chunk_counter:03d}"
                chunk_counter += 1

                chunks.append(
                    {
                        "chunk_id": chunk_id,
                        "file": file_name,
                        "page": page_num,
                        "section": current_section,
                        "kind": kind,
                        "text": text,
                        "char_count": len(text),
                        "bbox": _union_bbox(buf_bboxes),
                        "source": {
                            "file": file_name,
                            "page": page_num,
                            "line": None,
                            "section": current_section,
                            "quote": text,
                        },
                    }
                )
                buf_lines.clear()
                buf_bboxes.clear()

            for line in block.get("lines", []):
                dx, dy = line.get("dir", (1.0, 0.0))
                if abs(dy) > 0.5:
                    continue

                bbox = round_bbox(line["bbox"])
                text, _, _ = line_text_and_style(line)
                if not text or is_header_or_footer(text, bbox, page_h, repeating_margins):
                    continue

                portrait_chars += len(text)

                if is_in_table(bbox, tables):
                    flush_buffer()
                    continue

                key = (page_num, tuple(bbox))
                if key in heading_lookup:
                    flush_buffer()
                    current_section = heading_lookup[key]
                    in_note_context = False
                    continue

                buf_lines.append(text)
                buf_bboxes.append(bbox)

            flush_buffer()

        flags.extend(_detect_page_flags(page, page_num, portrait_chars))

    return chunks, flags