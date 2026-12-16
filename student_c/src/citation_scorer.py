from pathlib import Path
import json
import re
import pymupdf
from src.baseline import extract_plain_chunks
from src.layout_chunker import extract_layout_chunks

STATUSES = ("validated", "incorrect", "incomplete", "unverified")

# Normalizam doar spatiile, pastrand literele si valorile hardware
def normalize(text):
    return " ".join(text.split())


def status_of(value):
    return "validated" if value else "incorrect"


def combine(statuses):
    for status in ("incorrect", "incomplete", "unverified"):
        if status in statuses:
            return status
    return "validated"


def valid_string(value):
    return isinstance(value, str) and bool(value.strip())


# Aflam textul si pozitia fiecarei linii din PDF-ul original
def read_pages(pdf_path):
    pages = {}

    with pymupdf.open(pdf_path) as document:
        for number, page in enumerate(document, start=1):
            text = normalize(page.get_text())
            lines = []
            stream = ""
            rotated = page.rotation != 0

            for block in page.get_text("dict")["blocks"]:
                for line in block.get("lines", []):
                    if tuple(line["dir"]) != (1.0, 0.0):
                        rotated = True

                    value = normalize("".join(
                        span["text"] for span in line["spans"]
                    ))

                    if not value:
                        continue

                    if stream:
                        stream += " "

                    start = len(stream)
                    stream += value

                    lines.append({
                        "text": value,
                        "start": start,
                        "end": len(stream),
                        "bbox": list(line["bbox"])
                    })

            pages[number] = {
                "text": text,
                "stream": stream,
                "lines": lines,
                "scanned": not text and bool(page.get_images()),
                "rotated": rotated
            }

    return pages

# Confirmam pozitia titlurilor folosind linii efective din PDF
def section_anchors(sections, pages):
    anchors = {page: [] for page in pages}
    unresolved = {page: [] for page in pages}

    for section in sections:
        page = section.get("page")
        if page not in pages:
            continue

        section_id = section["id"]
        title = section["title"]
        heading = title if section_id == "rev" else f"{section_id} {title}"

        candidates = [
            line for line in pages[page]["lines"]
            if line["text"] == normalize(heading)
        ]

        if pages[page]["rotated"] or len(candidates) != 1:
            unresolved[page].append(section_id)
        else:
            anchors[page].append({
                "id": section_id,
                "y": candidates[0]["bbox"][1]
            })

    for page in anchors:
        anchors[page].sort(key=lambda anchor: anchor["y"])

    return anchors, unresolved
def quote_pattern(quote, whole_tokens):
    pattern = re.escape(quote)

    if whole_tokens:
        if re.match(r"\w", quote[0]):
            pattern = r"(?<!\w)" + pattern

        if re.match(r"\w", quote[-1]):
            pattern += r"(?!\w)"

    return re.compile(pattern)
# Localizam toate aparitiile citatului fara a alege dupa sectiunea dorita
def quote_positions(page_data, quote):
    positions = []
    offset = 0

    pattern = quote_pattern(quote, whole_tokens=True)

    while True:
        match = pattern.search(page_data["stream"], offset)

        if match is None:
            break

        start, end = match.span()

        lines = [
            line for line in page_data["lines"]
            if line["start"] < end and line["end"] > start
        ]

        if lines:
            positions.append({
                "top": min(line["bbox"][1] for line in lines),
                "bottom": max(line["bbox"][3] for line in lines)
            })

        offset = start + 1

    return positions


def belongs_to(observed, expected, sections):
    # O subsectiune apartine si parintelui ei; evitam ciclurile.
    visited = set()

    while observed is not None and observed not in visited:
        if observed == expected:
            return True

        visited.add(observed)
        matches = [s for s in sections if s["id"] == observed]
        observed = matches[0].get("parent_id") if len(matches) == 1 else None

    return False

# Apartenenta geometrica, separata de intervalul declarat de A
def check_membership(page, quote, section_id, pages, sections, anchors,
                     unresolved):
    data = pages[page]
    current = anchors[page]
    evidence = {"observed_sections": [], "positions": []}

    if data["rotated"] or not current or unresolved[page]:
        return "unverified", evidence

    positions = quote_positions(data, quote)
    evidence["positions"] = positions
    observed = []

    for position in positions:
        before = [a for a in current if a["y"] <= position["top"]]
        inside = [
            a for a in current
            if position["top"] < a["y"] < position["bottom"]
        ]

        if inside:
            observed.append(None)
        elif before:
            observed.append(before[-1]["id"])
        elif (page - 1 in pages and not pages[page - 1]["rotated"]
              and not unresolved[page - 1] and anchors[page - 1]):
            # Continuare numai de pe pagina imediat anterioara
            observed.append(anchors[page - 1][-1]["id"])
        else:
            observed.append(None)

    evidence["observed_sections"] = observed

    if not observed or None in observed:
        return "unverified", evidence

    matches = [
        belongs_to(value, section_id, sections) for value in observed
    ]

    if all(matches):
        return "validated", evidence
    if not any(matches):
        return "incorrect", evidence

    # Acelasi citat apare in sectiuni diferite
    return "unverified", evidence


def check_equal(actual, expected):
    if actual is None or expected is None or actual == "" or expected == "":
        return "incomplete"
    return status_of(actual == expected)

# Verificam ca datele randului sunt compatibile cu citatul din raw_cells
def check_row_values(record):
    if record["source_kind"] != "table_row":
        return "validated"

    cells = record.get("cells")
    raw = record.get("raw_cells")
    inherited = record.get("inherited_columns")

    if not all(isinstance(value, list) for value in (cells, raw, inherited)):
        return "incomplete"

    if len(cells) != len(raw):
        return "incorrect"

    if any(type(i) is not int or not 0 <= i < len(raw) for i in inherited):
        return "incorrect"

    for i, value in enumerate(raw):
        if i in inherited:
            if value is not None or not valid_string(cells[i]):
                return "incorrect"
        elif cells[i] != value:
            return "incorrect"

    return "validated"

# Unitate de evaluare: un chunk sau un rand de tabel
def score_citation(record, expected_file, pages, sections, anchors,
                   unresolved):
    source = record.get("source")
    source = source if isinstance(source, dict) else {}

    file = source.get("file")
    page = source.get("page")
    quote = source.get("quote")
    section = source.get("section")
    quote_ok = valid_string(quote) and len(normalize(quote)) >= 3

    checks = {
        "document": check_equal(file, expected_file),
        "container_document": check_equal(record.get("container_file"),
                                          expected_file),
        "object_file": check_equal(record.get("file"), file),
        "page": "incomplete" if page is None else status_of(
            type(page) is int and page in pages
        ),
        "object_page": "incomplete",
        "pdf_line": status_of(source.get("line") is None),
        "quote": "incomplete",
        "object_quote": "incomplete",
        "object_section": "incomplete",
        "section_exists": "incomplete",
        "section_page_range": "unverified",
        "section_membership": "unverified",
        "row_values_consistency": check_row_values(record),
        "inherited_values": (
            "unverified" if record.get("inherited_columns") else "validated"
        )
    }

    if (type(page) is int and isinstance(record.get("pages"), list)
            and record["pages"] and None not in record["pages"]):
        checks["object_page"] = status_of(page in record["pages"])

    if quote_ok and valid_string(record.get("object_quote")):
        checks["object_quote"] = status_of(
            normalize(quote) == normalize(record["object_quote"])
        )

    if valid_string(section) and valid_string(record.get("section")):
        checks["object_section"] = status_of(section == record["section"])

    quote_found = None
    reasons = []
    data = None

    if not quote_ok:
        reasons.append("missing_or_short_quote")
    elif checks["document"] == checks["page"] == "validated":
        data = pages[page]
        pattern=quote_pattern(normalize(quote),whole_tokens=record["source_kind"]!="chunk_proxy")
        quote_found=pattern.search(data["text"]) is not None

        if record.get("manual") or data["scanned"] or not data["text"]:
            checks["quote"] = "unverified"
            reasons.append("manual_or_no_text_layer")
        elif quote_found:
            checks["quote"] = "validated"
        elif data["rotated"]:
            checks["quote"] = "unverified"
            reasons.append("rotated_quote_not_found_in_reading_order")
        else:
            checks["quote"] = "incorrect"
            reasons.append("quote_not_found")
    else:
        checks["quote"] = "unverified"

    evidence = {"observed_sections": [], "positions": []}

    if valid_string(section):
        candidates = [s for s in sections if s["id"] == section]

        if not candidates:
            reasons.append("section_not_in_index")
        elif len(candidates) != 1:
            checks["section_exists"] = "unverified"
            reasons.append("ambiguous_section_id")
        else:
            checks["section_exists"] = "validated"
            start = candidates[0].get("page")
            end = candidates[0].get("end_page")

            if (checks["page"] == "validated"
                    and type(start) is int and type(end) is int
                    and 1 <= start <= end <= len(pages)):
                checks["section_page_range"] = status_of(start <= page <= end)

            if checks["quote"] == "validated":
                checks["section_membership"], evidence = check_membership(
                    page, normalize(quote), section, pages, sections,
                    anchors, unresolved
                )
    else:
        reasons.append("section_missing")

    if record.get("inherited_columns"):
        reasons.append("inherited_values_require_independent_review")

    text_keys = (
        "document", "container_document", "object_file",
        "page", "object_page", "pdf_line", "quote"
    )
    text_status = combine([checks[key] for key in text_keys])
    citation_status = combine(list(checks.values()))

    return {
        "id": record["id"],
        "source_kind": record["source_kind"],
        "source": source,
        "object_file": record.get("file"),
        "object_pages": record.get("pages"),
        "object_section": record.get("section"),
        "object_quote": record.get("object_quote"),
        "bbox": record.get("bbox"),
        "manual": bool(record.get("manual")),
        "scanned_page": data["scanned"] if data is not None else None,
        "rotated_page": data["rotated"] if data is not None else None,
        "inherited_columns": record.get("inherited_columns", []),
        "cells": record.get("cells"),
        "raw_cells": record.get("raw_cells"),
        "quote_found": quote_found,
        "checks": checks,
        "section_evidence": evidence,
        "reasons": reasons,
        "source_text_status": text_status,
        "citation_status": citation_status
    }

# Adaptoare de citire; nu modificam obiectele originale
def chunk_records(chunks, container_file, native=False):
    for chunk in chunks:
        source = chunk.get("source") if native else {
            "file": chunk.get("file"),
            "page": chunk.get("page"),
            "quote": chunk.get("text")
        }

        yield {
            "id": chunk.get("chunk_id") if native else chunk.get("id"),
            "source_kind": "native_chunk" if native else "chunk_proxy",
            "source": source,
            "container_file": container_file,
            "file": chunk.get("file"),
            "pages": [chunk.get("page")],
            "section": chunk.get("section") if native else None,
            "object_quote": chunk.get("text"),
            "manual": chunk.get("origin") == "manual_transcription",
            "bbox": chunk.get("bbox") if native else chunk.get("bboxes")
        }


def table_records(document):
    for table in document["tables"]:
        for number, row in enumerate(table["rows"], start=1):
            raw = row.get("raw_cells")
            quote = None

            if isinstance(raw, list):
                quote = " ".join(cell for cell in raw
                                 if isinstance(cell, str) and cell)

            yield {
                "id": f"{table['id']}:row{number}",
                "source_kind": "table_row",
                "source": row.get("source"),
                "container_file": document.get("file"),
                "file": table.get("file"),
                "pages": table.get("pages"),
                "section": table.get("section"),
                "object_quote": quote,
                "manual": table.get("method") == "manual_scan",
                "bbox": row.get("bbox"),
                "inherited_columns": row.get("inherited_columns"),
                "cells": row.get("cells"),
                "raw_cells": raw
            }


def summarize(details, key):
    counts = {status: 0 for status in STATUSES}

    for item in details:
        counts[item[key]] += 1

    total = len(details)

    return {
        "total": total,
        **counts,
        "accuracy": counts["validated"] / total if total else None
    }


def score_group(records, expected_file, pages, sections, anchors, unresolved,
                component, method):
    details = [
        score_citation(record, expected_file, pages, sections, anchors,
                       unresolved)
        for record in records
    ]

    return {
        "component": component,
        "method": method,
        "source_text_accuracy": summarize(details, "source_text_status"),
        "citation_accuracy": summarize(details, "citation_status"),
        "details": details
    }


def read_json(path):
    with path.open(encoding="utf-8-sig") as file:
        return json.load(file)


def evaluate_saved():
    ROOT = Path(__file__).resolve().parents[1]
    repo = ROOT.parent
    inputs = repo / "shared" / "handouts" / "inputs"

    folders = {
        "tmr_datasheet_rev0.9_draft.pdf": "tmr",
        "gpio_datasheet_v0.4.pdf": "gpio",
        "skb_architecture_spec_1.0.pdf": "skb"
    }

    results = []

    for filename, folder in folders.items():
        pdf_path = inputs / filename
        a_path = repo / "student_a" / "results" / f"student_a_{folder}.json"
        a = read_json(a_path)
        pages = read_pages(pdf_path)
        sections = a["sections"] if a.get("file") == filename else []
        anchors, unresolved = section_anchors(sections, pages)

        groups = []

        def add(records, component, method, input_path=None):
            group = score_group(records, filename, pages, sections,
                                anchors, unresolved, component, method)
            group["input_path"] = (
                input_path.relative_to(repo).as_posix()
                if input_path is not None else None
            )
            groups.append(group)

        baseline = extract_plain_chunks(pdf_path)
        layout, scanned = extract_layout_chunks(pdf_path)

        add(chunk_records(baseline, filename), "student_c", "baseline")
        add(chunk_records(layout, filename), "student_c", "layout_aware")
        add(chunk_records(a["chunks"], a.get("file"), native=True),
            "student_a", "saved", a_path)

        for method, name in (
            ("baseline", "tables.baseline.json"),
            ("improved", "tables.json")
        ):
            b_path = repo / "student_b" / "out" / folder / name
            add(table_records(read_json(b_path)), "student_b", method, b_path)

        results.append({
            "file": filename,
            "pdf_path": pdf_path.relative_to(repo).as_posix(),
            "section_index_path": a_path.relative_to(repo).as_posix(),
            "page_count": len(pages),
            "scanned_pages": [p for p, data in pages.items() if data["scanned"]],
            "rotated_pages": [p for p, data in pages.items() if data["rotated"]],
            "layout_scanned_pages": scanned,
            "section_anchors": anchors,
            "unresolved_anchors": unresolved,
            "groups": groups
        })

    report = {
        "metrics": ["source_text_accuracy", "citation_accuracy"],
        "policy": "all emitted units; only validated counts as correct",
        "pymupdf_version": pymupdf.VersionBind,
        "results": results
    }
    output_path = ROOT / "results" / "citation_scores.json"
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, ensure_ascii=False)

    for document in results:
        for group in document["groups"]:
            text = group["source_text_accuracy"]
            full = group["citation_accuracy"]
            print(document["file"], group["component"], group["method"],
                  f"text {text['validated']}/{text['total']}",
                  f"citation {full['validated']}/{full['total']}")

    print("Rezultate salvate in:", output_path)


if __name__ == "__main__":
    evaluate_saved()
