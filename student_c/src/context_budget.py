from pathlib import Path
import argparse
import hashlib
import json
import tempfile
import pymupdf
from src.baseline import extract_plain_chunks
from src.layout_chunker import extract_layout_chunks

CHAR_LIMIT = 500

def make_budget(total_tokens=2048, instruction_tokens=512,
                response_tokens=512):
    values = (total_tokens, instruction_tokens, response_tokens)

    if any(type(value) is not int for value in values):
        raise ValueError("Bugetele trebuie sa fie numere intregi.")

    if total_tokens <= 0 or instruction_tokens < 0 or response_tokens < 0:
        raise ValueError("Bugetul total trebuie sa fie pozitiv; rezervele >= 0.")

    evidence = total_tokens - instruction_tokens - response_tokens

    if evidence <= 0:
        raise ValueError("Trebuie sa ramana un buget pozitiv pentru informatie.")

    return {
        "total_tokens": total_tokens,
        "instruction_metadata_tokens": instruction_tokens,
        "response_tokens": response_tokens,
        "evidence_tokens": evidence
    }

def estimate_tokens(text):
    if not isinstance(text, str):
        raise ValueError("Textul trebuie sa fie un sir de caractere.")

    return len(text.encode("utf-8"))


def score_chunk(chunk, budget):
    text = chunk.get("text")

    chars = len(text) if isinstance(text, str) else None
    estimated = None

    if isinstance(text, str):
        try:
            estimated = estimate_tokens(text)
        except UnicodeEncodeError:
            pass

    valid = isinstance(text, str) and bool(text.strip()) and estimated is not None

    if not valid:
        char_status = "invalid"
        context_status = "invalid"
    else:
        char_status = "within_limit" if chars <= CHAR_LIMIT else "over_limit"
        context_status = (
            "within_budget" if estimated <= budget["evidence_tokens"]
            else "over_budget"
        )

    return {
        "id": chunk.get("id", chunk.get("chunk_id")),
        "file": chunk.get("file"),
        "page": chunk.get("page"),
        "section": chunk.get("section"),
        "origin": chunk.get("origin"),
        "char_count": chars,
        "reported_char_count": chunk.get("char_count"),
        "utf8_bytes": estimated,
        "estimated_tokens": estimated,
        "estimated_total_with_reserves": (
            estimated + budget["instruction_metadata_tokens"]
            + budget["response_tokens"] if estimated is not None else None
        ),
        "char_status": char_status,
        "context_status": context_status,
        "excess_chars": max(0, chars - CHAR_LIMIT) if chars is not None else None,
        "excess_estimated_tokens": (
            max(0, estimated - budget["evidence_tokens"])
            if estimated is not None else None
        ),
        "text_preview": text[:100] if isinstance(text, str) else None
    }


def statistics(values):
    measured = [value for value in values if value is not None]

    return {
        "measured_count": len(measured),
        "min": min(measured) if measured else None,
        "max": max(measured) if measured else None,
        "mean": sum(measured) / len(measured) if measured else None
    }


def summarize(details):
    total = len(details)

    char_ok = sum(item["char_status"] == "within_limit" for item in details)
    char_over = [item for item in details if item["char_status"] == "over_limit"]

    context_ok = sum(
        item["context_status"] == "within_budget" for item in details
    )
    context_over = [
        item for item in details if item["context_status"] == "over_budget"
    ]

    invalid = [item for item in details if item["context_status"] == "invalid"]

    return {
        "total_chunks": total,
        "invalid_count": len(invalid),
        "characters": {
            "limit": CHAR_LIMIT,
            **statistics([item["char_count"] for item in details]),
            "compliant": char_ok,
            "noncompliant": total - char_ok,
            "over_limit": len(char_over),
            "compliance_rate": char_ok / total if total else None,
            "violations": char_over
        },
        "estimated_context": {
            **statistics([item["estimated_tokens"] for item in details]),
            "compliant": context_ok,
            "noncompliant": total - context_ok,
            "over_budget": len(context_over),
            "compliance_rate": context_ok / total if total else None,
            "violations": context_over
        },
        "invalid_chunks": invalid
    }


def score_chunks(chunks, budget, component, method):
    details = [score_chunk(chunk, budget) for chunk in chunks]

    return {
        "component": component,
        "method": method,
        "character_limit_role": (
            "algorithmic_limit" if component == "student_c"
            else "comparative_reference_only"
        ),
        "summary": summarize(details),
        "details": details
    }

def synthetic_experiment(budget):
    results = []

    for length in (600, 1100):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / f"long_word_{length}.pdf"

            with pymupdf.open() as document:
                page = document.new_page(width=5000, height=200)
                page.insert_text((20, 30), "A" * length, fontsize=5)
                document.save(path)

            with pymupdf.open(path) as document:
                actual_length = len(document[0].get_text().strip())

            if actual_length != length:
                raise ValueError("PDF-ul sintetic nu contine lungimea asteptata.")

            baseline = extract_plain_chunks(path, chunk_size=CHAR_LIMIT)
            layout, _ = extract_layout_chunks(path, chunk_size=CHAR_LIMIT)

            results.append({
                "source_chars": actual_length,
                "description": "single unbroken ASCII word",
                "methods": [
                    score_chunks(baseline, budget, "student_c", "baseline"),
                    score_chunks(layout, budget, "student_c", "layout_aware")
                ]
            })

    return results


def read_json(path):
    with path.open(encoding="utf-8-sig") as file:
        return json.load(file)


def evaluate(budget):
    ROOT = Path(__file__).resolve().parents[1]
    repo = ROOT.parent
    inputs = repo / "shared" / "handouts" / "inputs"

    files = {
        "tmr_datasheet_rev0.9_draft.pdf": "tmr",
        "gpio_datasheet_v0.4.pdf": "gpio",
        "skb_architecture_spec_1.0.pdf": "skb"
    }

    results = []

    for filename, folder in files.items():
        pdf_path = inputs / filename
        a_path = repo / "student_a" / "results" / f"student_a_{folder}.json"
        a = read_json(a_path)

        if a.get("file") != filename:
            raise ValueError("Document A diferit de cel asteptat: " + filename)

        baseline = extract_plain_chunks(pdf_path, chunk_size=CHAR_LIMIT)
        layout, scanned = extract_layout_chunks(pdf_path, chunk_size=CHAR_LIMIT)

        groups = [
            score_chunks(baseline, budget, "student_c", "baseline"),
            score_chunks(layout, budget, "student_c", "layout_aware"),
            score_chunks(a["chunks"], budget, "student_a", "saved")
        ]

        groups[2]["input_path"] = a_path.relative_to(repo).as_posix()
        groups[2]["input_sha256"] = hashlib.sha256(a_path.read_bytes()).hexdigest()

        results.append({
            "file": filename,
            "pdf_path": pdf_path.relative_to(repo).as_posix(),
            "pdf_sha256": hashlib.sha256(pdf_path.read_bytes()).hexdigest(),
            "layout_scanned_pages": scanned,
            "groups": groups
        })

    aggregate = []

    for component, method in (
        ("student_c", "baseline"),
        ("student_c", "layout_aware"),
        ("student_a", "saved")
    ):
        details = [
            item for document in results for group in document["groups"]
            if group["component"] == component and group["method"] == method
            for item in group["details"]
        ]
        aggregate.append({
            "component": component,
            "method": method,
            "summary": summarize(details)
        })

    report = {
        "budget": budget,
        "budget_origin": "configurable M2 working assumption, not a M1 token limit",
        "estimator": {
            "name": "one_estimated_token_per_utf8_byte",
            "exact_token_count": False,
            "model": None,
            "scope": "raw chunk text only; reserves are assumed, not measured",
            "limitations": "conservative proxy, not a universal tokenizer bound"
        },
        "pymupdf_version": pymupdf.VersionBind,
        "ram_benchmark": {
            "target_gb": 8,
            "measured": False,
            "reason": "No LLM loaded; model memory and actual context not benchmarked"
        },
        "results": results,
        "aggregate": aggregate,
        "synthetic_experiment": synthetic_experiment(budget)
    }

    output_path = ROOT / "results" / "context_budget.json"
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, ensure_ascii=False)

    for document in results:
        for group in document["groups"]:
            summary = group["summary"]
            chars = summary["characters"]
            context = summary["estimated_context"]
            print(document["file"], group["component"], group["method"],
                  f"chars {chars['compliant']}/{summary['total_chunks']}",
                  f"estimated context {context['compliant']}/{summary['total_chunks']}",
                  f"max chars {chars['max']}",
                  f"max estimated tokens {context['max']}")

    print("Rezultate salvate in:", output_path)


def main():
    parser = argparse.ArgumentParser(description="Offline context budget proxy")
    parser.add_argument("--context-tokens", type=int, default=2048)
    parser.add_argument("--instruction-tokens", type=int, default=512,
                        help="Reserve for instructions and metadata")
    parser.add_argument("--response-tokens", type=int, default=512)
    args = parser.parse_args()

    try:
        budget = make_budget(args.context_tokens, args.instruction_tokens,
                             args.response_tokens)
    except ValueError as error:
        parser.error(str(error))

    evaluate(budget)


if __name__ == "__main__":
    main()
