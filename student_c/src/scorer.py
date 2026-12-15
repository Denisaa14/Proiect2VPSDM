
from pathlib import Path
import json

from src.baseline import extract_plain_chunks
from src.layout_chunker import extract_layout_chunks


# Normalizarea textului pentru comparatie
def normalize(text):
    return " ".join(text.casefold().split())


# Cautarea informatiei in documentul si pe pagina corecta
def check_text(chunks, expected_text, page, expected_file):
    expected = normalize(expected_text)
    matches = []

    if expected:
        for chunk in chunks:
            if (
                isinstance(chunk.get("id"), str)
                and chunk["id"].strip()
                and isinstance(chunk.get("file"), str)
                and chunk["file"].strip()
                and chunk["file"] == expected_file
                and type(chunk.get("page")) is int
                and chunk["page"] > 0
                and chunk["page"] == page
                and isinstance(chunk.get("text"), str)
                and expected in normalize(chunk["text"])
            ):
                matches.append(chunk["id"])

    return {
        "expected_text": expected_text,
        "expected_page": page,
        "matched": bool(matches),
        "matching_chunks": matches
    }

# Evaluarea continutului pe baza seed-ului
def score_chunks(chunks, gold):
    checks = []
    expected_file = gold["file"]

    # Verificarea titlurilor sectiunilor
    for section in gold["sections"]:
        result = check_text(
            chunks,
            section["title"],
            section["page"],
            expected_file
        )

        result["type"] = "section_title"
        result["reference_id"] = section["id"]
        checks.append(result)

    # Verificarea legendei si antetului tabelelor
    for table in gold["tables"]:
        page = table["pages"][0]

        caption_result = check_text(
            chunks,
            table["caption"],
            page,
            expected_file
        )

        caption_result["type"] = "table_caption"
        caption_result["reference_id"] = table["id"]
        checks.append(caption_result)

        header_result = check_text(
            chunks,
            " ".join(table["header"]),
            page,
            expected_file
        )

        header_result["type"] = "table_header"
        header_result["reference_id"] = table["id"]
        checks.append(header_result)

    passed = sum(check["matched"] for check in checks)
    total = len(checks)

    return {
        "total_checks": total,
        "passed_checks": passed,
        "failed_checks": total - passed,
        "match_rate": passed / total if total else None,
        "checks": checks
    }

# Evaluarea obiectelor structurate din seed
def score_records(expected_records, actual_records, fields):
    checks = []

    for expected in expected_records:
        candidates = [
            record for record in actual_records
            if record["id"] == expected["id"]
        ]

        actual = candidates[0] if len(candidates) == 1 else None
        field_checks = {}

        for field in fields:
            value = actual.get(field) if actual is not None else None

            # In seed avem numarul randurilor,
            # iar in rezultatul B avem lista randurilor
            if field == "rows" and isinstance(value, list):
                value = len(value)

            field_checks[field] = {
                "expected": expected[field],
                "actual": value,
                "matched": actual is not None
                and value == expected[field]
            }

        checks.append({
            "reference_id": expected["id"],
            "id_found": len(candidates) == 1,
            "matched": len(candidates) == 1 and all(
                item["matched"]
                for item in field_checks.values()
            ),
            "fields": field_checks
        })

    passed = sum(check["matched"] for check in checks)
    total = len(checks)

    return {
        "total_checks": total,
        "passed_checks": passed,
        "failed_checks": total - passed,
        "match_rate": passed / total if total else None,
        "checks": checks
    }


# Evaluarea rezultatelor Studentilor A si B
def score_structured(gold, student_a, student_b):

    if (
        student_a["file"] != gold["file"]
        or student_b["file"] != gold["file"]
    ):
        raise ValueError(
            "Rezultatele A/B nu corespund seed-ului."
        )

    sections = student_a["sections"]
    tables = student_b["tables"]

    section_index = {
        section["id"]: section
        for section in sections
    }

    invalid_chunks = []

    # Verificarea consistentei referintelor din chunk-uri
    for chunk in student_a["chunks"]:

        section = section_index.get(chunk["section"])
        source = chunk["source"]

        if (
            section is None
            or not 1 <= chunk["page"] <= student_a["page_count"]
            or not section["page"] <= chunk["page"] <= section["end_page"]
            or chunk["file"] != gold["file"]
            or any(
                source[key] != chunk[key]
                for key in ["file", "page", "section"]
            )
        ):
            invalid_chunks.append(chunk["chunk_id"])

    # Identificarea tabelelor fara sectiune corespondenta
    unresolved_tables = [
        {
            "table_id": table["id"],
            "section": table["section"]
        }
        for table in tables
        if table["section"] not in section_index
    ]

    return {
        "sections": score_records(
            gold["sections"],
            sections,
            ["title", "page"]
        ),
        "tables": score_records(
            gold["tables"],
            tables,
            [
                "caption",
                "pages",
                "split_across_pages",
                "header",
                "rows"
            ]
        ),
        "chunk_reference_consistency": {
            "total": len(student_a["chunks"]),
            "valid": len(student_a["chunks"]) - len(invalid_chunks),
            "invalid_chunk_ids": invalid_chunks
        },
        "unresolved_table_section_links": unresolved_tables
    }

if __name__ == "__main__":
    ROOT = Path(__file__).resolve().parents[1]
    HANDOUTS = ROOT.parent / "shared" / "handouts"

    pdf_path = HANDOUTS / "inputs" / "tmr_datasheet_rev0.9_draft.pdf"
    gold_path = HANDOUTS / "seed" / "tmr_pages_1_2.gold.json"

    with open(gold_path, encoding="utf-8-sig") as file:
        gold = json.load(file)

    if gold["file"] != pdf_path.name:
        raise ValueError("Seed-ul nu corespunde documentului PDF.")

    baseline_chunks = extract_plain_chunks(pdf_path)

    layout_chunks, scanned_pages = extract_layout_chunks(
        pdf_path
    )

    results = {
        "file": pdf_path.name,
        "seed": gold_path.name,
        "metric": "seed_text_evidence_coverage",
        "baseline": score_chunks(baseline_chunks, gold),
        "layout_aware": score_chunks(layout_chunks, gold),
        "scanned_pages": scanned_pages,
        "limitations": [
            "Checks text evidence on expected pages.",
            "Does not validate section hierarchy.",
            "Does not validate table row count or cell accuracy.",
            "Does not validate multi-page table reconstruction."
        ]
    }

    
    # Citirea rezultatelor structurate ale colegilor
    student_a_path = ROOT.parent / "student_a" / "results" / "student_a_tmr.json"
    student_b_path = ROOT.parent / "student_b" / "results" / "student_b_tmr.json"

    if student_a_path.exists() and student_b_path.exists():

        with open(student_a_path, encoding="utf-8-sig") as file:
            student_a = json.load(file)

        with open(student_b_path, encoding="utf-8-sig") as file:
            student_b = json.load(file)

        results["structured"] = score_structured(
            gold, student_a, student_b
        )

        structured = results["structured"]

        print(
            "Student A - sectiuni:",
            structured["sections"]["passed_checks"],
            "/",
            structured["sections"]["total_checks"]
        )

        print(
            "Student B - tabele:",
            structured["tables"]["passed_checks"],
            "/",
            structured["tables"]["total_checks"]
        )

        print(
            "Referinte consistente:",
            structured["chunk_reference_consistency"]["valid"],
            "/",
            structured["chunk_reference_consistency"]["total"]
        )

        print(
            "Legaturi tabel-sectiune nerezolvate:",
            len(structured["unresolved_table_section_links"])
        )

    else:
        results["structured"] = {
            "status": "not_evaluated",
            "reason": "Missing Student A or Student B output."
        }
        print("ATENTIE: Evaluarea structurata nu a fost efectuata.")

    output_path = ROOT / "results" / "score_seed.json"
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4, ensure_ascii=False)

    for method in ["baseline", "layout_aware"]:
        score = results[method]

        print(
            method,
            ":",
            score["passed_checks"],
            "/",
            score["total_checks"]
        )

    print("Rezultate salvate in:", output_path)
