
from pathlib import Path
import json


def find_fragments(gold, document):
    fragments = []
    rule = None
    pages = gold["pages"]
    covered = []

    def finish(status):
        return {
            "status": status,
            "match_rule": rule,
            "fragments": fragments,
            "covered_pages": covered,
            "uncovered_pages": [
                p for p in pages if p not in covered
            ]
        }

    if document.get("file") != gold["file"]:
        return finish("wrong_document")

    tables = document["tables"]

    if any(t.get("file") != gold["file"] for t in tables):
        return finish("wrong_document")

    candidates = [
        t for t in tables
        if t["pages"] and t["pages"][0] == pages[0]
        and t["header"] == gold["header"]
        and t["section"] == gold["section"]
    ]

    rule = "page_header_section"

    # Identificare alternativa prin ID si pagina
    if not candidates:
        candidates = [
            t for t in tables
            if t["pages"] and t["pages"][0] == pages[0]
            and t["id"] == gold["id"]
        ]
        rule = "id_page"

    if len(candidates) > 1:
        return finish("ambiguous_start")

    if not candidates:
        return finish("missing_table")

    fragment = candidates[0]

    while True:
        new_pages = covered + fragment["pages"]

        if new_pages != pages[:len(new_pages)]:
            return finish("unresolved_order")

        fragments.append(fragment)
        covered = new_pages

        if covered == pages:
            return finish("matched")

        next_page = pages[len(covered)]

        candidates = [
            t for t in tables
            if t["pages"] and t["pages"][0] == next_page
            and t["header"] == gold["header"]
            and t["section"] == gold["section"]
            and not t.get("caption")
        ]

        if len(candidates) > 1:
            return finish("ambiguous_continuation")

        if not candidates:
            return finish("partial")

        fragment = candidates[0]


def compare_cells(expected, actual):
    counts = {
        "correct": 0,
        "incorrect": 0,
        "missing": 0,
        "extra": 0
    }

    differences = {
        "incorrect": [],
        "missing": [],
        "extra": []
    }

    for i in range(max(len(expected), len(actual))):
        gold_row = expected[i] if i < len(expected) else []
        actual_row = actual[i] if i < len(actual) else []

        for j in range(max(len(gold_row), len(actual_row))):
            expected_present = j < len(gold_row)
            actual_present = j < len(actual_row)

            e = gold_row[j] if expected_present else None
            a = actual_row[j] if actual_present else None

            if not expected_present:
                status = "extra"
            elif not actual_present:
                status = "missing"
            elif type(e) is type(a) and e == a:
                status = "correct"
            else:
                status = "incorrect"

            counts[status] += 1

            if status != "correct":
                differences[status].append({
                    "row": i + 1,
                    "column": j + 1,
                    "expected": e,
                    "actual": a,
                    "expected_present": expected_present,
                    "actual_present": actual_present
                })

    total = sum(len(row) for row in expected)

    return {
        **counts,
        "total": total,
        "accuracy": counts["correct"] / total if total else None,
        "differences": differences
    }

def score_table(gold, document):
    alignment = find_fragments(gold, document)
    fragments = alignment.pop("fragments")

    alignment["fragment_ids"] = [
        t["id"] for t in fragments
    ]

    score = None

    if alignment["status"] in (
        "matched", "partial", "missing_table"
    ):
        actual = [
            row["cells"]
            for t in fragments
            for row in t["rows"]
        ]

        score = compare_cells(gold["rows"], actual)

    return {
        "file": gold["file"],
        "table_id": gold["id"],
        "gold_cells": sum(len(row) for row in gold["rows"]),
        "alignment": alignment,
        "score": score
    }


def evaluate_saved(root):
    member_b = root.parent / "student_b"

    gold_path = (
        member_b / "member_b" / "gold" / "examples.json"
    )

    examples = json.loads(
        gold_path.read_text(encoding="utf-8-sig")
    )

    folders = {
        "tmr_datasheet_rev0.9_draft.pdf": "tmr",
        "gpio_datasheet_v0.4.pdf": "gpio",
        "skb_architecture_spec_1.0.pdf": "skb"
    }

    methods = {
        "baseline": "tables.baseline.json",
        "improved": "tables.json"
    }

    results = []

    for gold in examples:
        for method, filename in methods.items():
            source = (
                member_b / "out" /
                folders[gold["file"]] / filename
            )

            document = json.loads(
                source.read_text(encoding="utf-8-sig")
            )

            result = score_table(gold, document)
            result["method"] = method
            result["source"] = source.relative_to(
                root.parent
            ).as_posix()

            results.append(result)

    return {
        "metric": "gold_cell_accuracy",
        "scope": "student_b_saved_table_extraction",
        "gold_file": gold_path.relative_to(
            root.parent
        ).as_posix(),
        "results": results
    }


if __name__ == "__main__":
    ROOT = Path(__file__).resolve().parents[1]

    report = evaluate_saved(ROOT)

    output = ROOT / "results" / "table_scores.json"

    output.parent.mkdir(parents=True, exist_ok=True)

    output.write_text(
        json.dumps(report, indent=4, ensure_ascii=False),
        encoding="utf-8"
    )

    for result in report["results"]:
        score = result["score"]

        if score is None:
            print(
                result["file"],
                result["method"],
                result["alignment"]["status"]
            )
        else:
            print(
                result["file"],
                result["method"],
                score["correct"], "/", score["total"],
                "incorrect:", score["incorrect"],
                "missing:", score["missing"],
                "extra:", score["extra"]
            )

    print("Rezultate salvate in:", output)
