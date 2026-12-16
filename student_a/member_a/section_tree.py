"""Extract a hierarchical section tree from a datasheet PDF using PyMuPDF."""

from __future__ import annotations
from collections import Counter

import re
import statistics
from typing import Any

import pymupdf

HEADING_RE = re.compile(r"^(\d+(?:\.\d+)*)\.?\s+(.+)$")
HEADER_FOOTER_PATTERNS = re.compile(
    r"^(?:"
    r"-\s*\d+\s*-|"                      # - 1 -
    r"page\s+\d+(?:\s+of\s+\d+)?|"       # Page 1 of 6
    r"\d+\s*/\s*\d+|"                    # 1/1 or 2 / 5
    r".*\|.*|"                           # TMR-Lite datasheet | rev 0.9 DRAFT | internal
    r".*(?:confidential|internal|draft).*"  # SKB-Stream - Architecture spec - ... - project confidential
    r")$",
    re.IGNORECASE,
)
UNNUMBERED_HEADINGS = {
    "revision history": "rev",
}

def _normalize_margin_line(text: str) -> str:
    return re.sub(r"\d+", "#", re.sub(r"\s+", " ", text).strip().lower())

def find_repeating_margin_lines(doc: pymupdf.Document) -> set[str]:
    """Return normalized lines that repeat in top/bottom 10% margins across >= 2 pages."""
    if len(doc) < 2:
        return set()
    page_hits: Counter[str] = Counter()
    for page in doc:
        page_h = float(page.rect.height)
        seen_on_page: set[str] = set()
        for block in page.get_text("dict").get("blocks", []):
            if block.get("type") != 0:
                continue
            for line in block.get("lines", []):
                bbox = line["bbox"]
                if bbox[1] < page_h * 0.10 or bbox[3] > page_h * 0.90:
                    text = "".join(s.get("text", "") for s in line.get("spans", [])).strip()
                    norm = _normalize_margin_line(text)
                    if norm and len(norm) <= 120:
                        seen_on_page.add(norm)
        for norm in seen_on_page:
            page_hits[norm] += 1
    return {norm for norm, count in page_hits.items() if count >= 2}



def round_bbox(bbox: tuple[float, float, float, float] | list[float]) -> list[float]:
    return [round(float(v), 2) for v in bbox]


def overlap_ratio(inner: list[float], outer: list[float]) -> float:
    """Return fraction of `inner` box area covered by `outer` box."""
    ix0 = max(inner[0], outer[0])
    iy0 = max(inner[1], outer[1])
    ix1 = min(inner[2], outer[2])
    iy1 = min(inner[3], outer[3])
    if ix1 <= ix0 or iy1 <= iy0:
        return 0.0
    inter = (ix1 - ix0) * (iy1 - iy0)
    area = max((inner[2] - inner[0]) * (inner[3] - inner[1]), 1e-6)
    return inter / area


def get_table_bboxes(page: pymupdf.Page) -> list[list[float]]:
    """Detect table bounding boxes so headings/chunks ignore raw table cells."""
    if not hasattr(page, "find_tables"):
        return []
    finder = page.find_tables()
    return [round_bbox(t.bbox) for t in getattr(finder, "tables", [])]


def is_in_table(bbox: list[float], table_bboxes: list[list[float]], threshold: float = 0.5) -> bool:
    return any(overlap_ratio(bbox, tb) >= threshold for tb in table_bboxes)


def is_header_or_footer(
    text: str,
    bbox: list[float],
    page_height: float,
    repeating_margins: set[str] | None = None,
) -> bool:
    clean = re.sub(r"\s+", " ", text).strip()
    if not clean:
        return True
    in_top = bbox[1] < page_height * 0.10
    in_bottom = bbox[3] > page_height * 0.90
    if not (in_top or in_bottom):
        return False
    if repeating_margins and _normalize_margin_line(clean) in repeating_margins:
        return True
    if HEADER_FOOTER_PATTERNS.match(clean):
        return True
    return False


def line_text_and_style(line: dict[str, Any]) -> tuple[str, float, bool]:
    """Extract joined text, max font size, and bold flag for a PyMuPDF line."""
    spans = [s for s in line.get("spans", []) if s.get("text", "").strip()]
    if not spans:
        return "", 0.0, False
    text = "".join(s["text"] for s in line["spans"]).strip()
    text = re.sub(r"\s+", " ", text)
    max_size = max(float(s["size"]) for s in spans)
    is_bold = all(bool(s["flags"] & 16) for s in spans)
    return text, max_size, is_bold


def compute_body_font_size(doc: pymupdf.Document) -> float:
    """Estimate normal body text size as the median span size across the PDF."""
    sizes: list[float] = []
    for page in doc:
        pdict = page.get_text("dict")
        for block in pdict.get("blocks", []):
            if block.get("type") != 0:
                continue
            for line in block.get("lines", []):
                dx, dy = line.get("dir", (1.0, 0.0))
                if abs(dy) > 0.5:  # ignore rotated text
                    continue
                for span in line.get("spans", []):
                    txt = span.get("text", "").strip()
                    if len(txt) >= 3:
                        sizes.append(round(float(span["size"]), 1))
    return statistics.median(sizes) if sizes else 10.0


def _resolve_parent(sec_id: str, existing_ids: set[str]) -> str | None:
    parts = sec_id.split(".")
    while len(parts) > 1:
        parts.pop()
        candidate = ".".join(parts)
        if candidate in existing_ids:
            return candidate
    return None


def extract_sections(
    doc: pymupdf.Document,
    table_bboxes_by_page: dict[int, list[list[float]]],
    repeating_margins: set[str] | None = None,
) -> tuple[list[dict[str, Any]], dict[tuple[int, tuple[float, ...]], str]]:
    """
    Build the section tree and return:
      1. `sections`: list of section dicts matching t02_common.schema.json
      2. `heading_lookup`: map of (page_num, rounded_line_bbox) -> section_id
         so the chunker knows which lines switch the active section.
    """
    body_size = compute_body_font_size(doc)
    sections: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    heading_lookup: dict[tuple[int, tuple[float, ...]], str] = {}

    for page_idx, page in enumerate(doc):
        page_num = page_idx + 1
        page_h = float(page.rect.height)
        tables = table_bboxes_by_page.get(page_num, [])
        pdict = page.get_text("dict")

        for block in pdict.get("blocks", []):
            if block.get("type") != 0:
                continue
            for line in block.get("lines", []):
                dx, dy = line.get("dir", (1.0, 0.0))
                if abs(dy) > 0.5:
                    continue
                bbox = round_bbox(line["bbox"])
                text, size, is_bold = line_text_and_style(line)
                if not text or is_header_or_footer(text, bbox, page_h, repeating_margins):
                    continue
                if is_in_table(bbox, tables):
                    continue

                match = HEADING_RE.match(text)
                if match:
                    sec_id, title = match.group(1), match.group(2).strip()
                    looks_like_heading = (size >= body_size * 1.05) or is_bold
                    if not looks_like_heading or len(title) > 120 or title.endswith("."):
                        continue
                elif text.lower() in UNNUMBERED_HEADINGS:
                    sec_id = UNNUMBERED_HEADINGS[text.lower()]
                    title = text
                else:
                    continue

                if sec_id not in seen_ids:
                    level = sec_id.count(".") + 1
                    sections.append(
                        {
                            "id": sec_id,
                            "parent_id": _resolve_parent(sec_id, seen_ids),
                            "level": level,
                            "title": title,
                            "page": page_num,
                            "end_page": page_num,
                            "bbox": bbox,
                        }
                    )
                    seen_ids.add(sec_id)

                heading_lookup[(page_num, tuple(bbox))] = sec_id

    return sections, heading_lookup


def finalize_section_end_pages(
    sections: list[dict[str, Any]],
    chunks: list[dict[str, Any]],
    table_bboxes_by_page: dict[int, list[list[float]]] | None = None,
    flags: list[dict[str, Any]] | None = None,
) -> None:
    """Update each section's end_page from its chunks, tables, and nested child sections."""
    max_page_by_sec: dict[str, int] = {s["id"]: s["page"] for s in sections}

    for chunk in chunks:
        sec = chunk["section"]
        if sec in max_page_by_sec:
            max_page_by_sec[sec] = max(max_page_by_sec[sec], chunk["page"])

    if table_bboxes_by_page:
        special_pages = {
            f["page"]
            for f in (flags or [])
            if f.get("type") in {"scan", "rotated_table"}
        }
        for page_num, table_bboxes in sorted(table_bboxes_by_page.items()):
            if not table_bboxes or page_num in special_pages:
                continue
            for tb in table_bboxes:
                same_page_above = [
                    s
                    for s in sections
                    if s["page"] == page_num
                    and s.get("bbox") is not None
                    and s["bbox"][1] < tb[1]
                ]
                if same_page_above:
                    owner = max(same_page_above, key=lambda s: s["bbox"][1])["id"]
                else:
                    prev_sections = [s for s in sections if s["page"] < page_num]
                    if not prev_sections:
                        continue
                    owner = prev_sections[-1]["id"]
                if owner in max_page_by_sec:
                    max_page_by_sec[owner] = max(max_page_by_sec[owner], page_num)

    # Propagate child end_pages upward to parents (deepest levels first)
    for sec in sorted(sections, key=lambda s: s["level"], reverse=True):
        sid = sec["id"]
        sec["end_page"] = max_page_by_sec[sid]
        pid = sec["parent_id"]
        if pid in max_page_by_sec:
            max_page_by_sec[pid] = max(max_page_by_sec[pid], sec["end_page"])