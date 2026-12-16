from pathlib import Path
from difflib import SequenceMatcher
import hashlib
import json
import re
import pymupdf
from src.baseline import extract_plain_chunks
from src.layout_chunker import extract_layout_chunks

LIMIT = 500
JOIN_RULES = {"baseline": "", "layout_aware": " "}
STATUSES = ("intact", "fragmented", "absent")

# Normalizarea conserva majusculele, cifrele si punctuatia
def normalize(text):
    return " ".join(text.split())

def page_runs(chunks, file, page):
    runs = []
    current = []

    for chunk in chunks:
        if (chunk.get("file") == file and chunk.get("page") == page
                and type(chunk.get("page")) is int
                and isinstance(chunk.get("text"), str)
                and isinstance(chunk.get("id"), str)):
            current.append(chunk)
        elif current:
            runs.append(current)
            current = []

    if current:
        runs.append(current)

    return runs

def join_chunks(chunks, method):
    # Baseline fragmenteaza sirul original inclusiv in interiorul cuvintelor.
    # Layout-aware separa blocuri/parti la limite de cuvinte.
    return normalize(JOIN_RULES[method].join(chunk["text"] for chunk in chunks))
def evidence_pattern(quote):
    pattern = r"\s+".join(
        re.escape(token) for token in quote.split()
    )

    if re.match(r"\w", quote[0]):
        pattern = r"(?<!\w)" + pattern

    if re.match(r"\w", quote[-1]):
        pattern += r"(?!\w)"

    return re.compile(pattern)


def matching_windows(run, method, pattern):
    separator = JOIN_RULES[method]
    text = separator.join(
        chunk["text"] for chunk in run
    )

    spans = []
    offset = 0

    for chunk in run:
        end = offset + len(chunk["text"])
        spans.append((offset, end))
        offset = end + len(separator)

    offset = 0

    while True:
        match = pattern.search(text, offset)

        if match is None:
            break

        indices = [
            i for i, (start, end) in enumerate(spans)
            if start < match.end()
            and end > match.start()
        ]

        if indices:
            yield run[indices[0]:indices[-1] + 1]

        offset = match.start() + 1
# Verificarea unui exemplu independent de generarea chunk-urilor
def score_reference(example, chunks, method, limit=LIMIT):
    quote = normalize(example["text"])

    if not quote:
        raise ValueError("Text gold gol: " + example["id"])

    runs = page_runs(chunks, example["file"], example["page"])
    result = {
        "id": example["id"],
        "file": example["file"],
        "page": example["page"],
        "category": example["category"],
        "text": example["text"],
        "raw_reference_chars": len(example["text"]),
        "normalized_reference_chars": len(quote),
        "eligible_single_chunk": len(quote) <= limit,
        "status": "absent",
        "matching_chunk_ids": [],
        "minimum_chunks": None,
        "longest_exact_token_run_if_absent": None
    }

    pattern = evidence_pattern(quote)
    single = []
    best = None

    for run in runs:
        for window in matching_windows(
            run, method, pattern
        ):
            if len(window) == 1:
                chunk_id = window[0]["id"]

                if chunk_id not in single:
                    single.append(chunk_id)

            elif best is None or len(window) < len(best):
                best = window

    if single:
        result["status"] = "intact"
        result["matching_chunk_ids"] = single
        result["minimum_chunks"] = 1
        return result

    if best is not None:
        result["status"] = "fragmented"
        result["matching_chunk_ids"] = [chunk["id"] for chunk in best]
        result["minimum_chunks"] = len(best)
    else:
        tokens = quote.split()
        longest = 0

        for run in runs:
            match = SequenceMatcher(
                None, tokens, join_chunks(run, method).split(),
                autojunk=False
            ).find_longest_match()

            longest = max(longest, match.size)

        result["longest_exact_token_run_if_absent"] = longest
        result["reference_tokens"] = len(tokens)

    return result


def summarize(details):
    counts = {status: 0 for status in STATUSES}

    for detail in details:
        counts[detail["status"]] += 1

    total = len(details)

    return {
        "total": total,
        **counts,
        "covered": counts["intact"] + counts["fragmented"],
        "coverage_rate": (
            (counts["intact"] + counts["fragmented"]) / total if total else None
        ),
        "intact_rate": counts["intact"] / total if total else None,
        "fragmentation_rate": counts["fragmented"] / total if total else None,
        "absence_rate": counts["absent"] / total if total else None
    }


def score_size(chunks, limit=LIMIT):
    lengths = [len(chunk["text"]) for chunk in chunks]

    oversized = [
        {
            "id": chunk["id"],
            "file": chunk["file"],
            "page": chunk["page"],
            "chars": len(chunk["text"])
        }
        for chunk in chunks if len(chunk["text"]) > limit
    ]

    total = len(chunks)
    compliant = total - len(oversized)

    return {
        "limit": limit,
        "total_chunks": total,
        "compliant": compliant,
        "oversized_count": len(oversized),
        "compliance_rate": compliant / total if total else None,
        "max_chars": max(lengths) if lengths else None,
        "oversized_chunks": oversized
    }


def read_pages(pdf_path):
    with pymupdf.open(pdf_path) as document:
        return {
            number: {
                "text": normalize(page.get_text()),
                "scanned": not page.get_text().strip() and bool(page.get_images())
            }
            for number, page in enumerate(document, start=1)
        }

def validate_examples(examples, pages, file):
    ids = set()
    occurrences = {}

    for example in examples:
        if example["id"] in ids:
            raise ValueError("ID gold duplicat: " + example["id"])

        ids.add(example["id"])

        if example["file"] != file or type(example["page"]) is not int:
            raise ValueError("Referinta gold invalida: " + example["id"])

        page = pages.get(example["page"])
        text = normalize(example["text"])

        if page is None or not text or page["scanned"]:
            raise ValueError("Pagina/text gold neverificabil: " + example["id"])

        count = sum(1 for _ in evidence_pattern(text).finditer(page["text"]))

        if not count:
            raise ValueError("Text gold absent din PDF: " + example["id"])

        occurrences[example["id"]] = count

    return occurrences


def score_method(examples, chunks, method, pages, file, occurrences,
                 limit=LIMIT):
    details = [
        score_reference(example, chunks, method, limit) for example in examples
    ]

    for item in details:
        item["source_occurrences"] = occurrences[item["id"]]

    eligible = [d for d in details if d["eligible_single_chunk"]]
    long = [d for d in details if not d["eligible_single_chunk"]]

    reconstruction = []

    for page, data in pages.items():
        runs = page_runs(chunks, file, page)
        restored = join_chunks(runs[0], method) if len(runs) == 1 else None
        reconstruction.append({
            "page": page,
            "scanned": data["scanned"],
            "chunk_count": sum(len(run) for run in runs),
            "normalized_page_equal": (
                None if data["scanned"] else
                (restored == data["text"] if restored is not None else
                 (not runs and not data["text"]))
            )
        })

    return {
        "method": method,
        "all_references": summarize(details),
        "eligible_single_chunk": summarize(eligible),
        "overlength_references": summarize(long),
        "by_category": {
            category: summarize([d for d in details if d["category"] == category])
            for category in sorted({d["category"] for d in details})
        },
        "size": score_size(chunks, limit),
        "page_reconstruction": reconstruction,
        "details": details
    }


def evaluate():
    ROOT = Path(__file__).resolve().parents[1]
    inputs = ROOT.parent / "shared" / "handouts" / "inputs"
    gold_path = ROOT / "gold" / "chunking_examples.json"

    with gold_path.open(encoding="utf-8-sig") as file:
        gold = json.load(file)

    files = sorted({example["file"] for example in gold["examples"]})
    all_ids = [example["id"] for example in gold["examples"]]
    if len(all_ids) != len(set(all_ids)):
        raise ValueError("ID-uri gold duplicate")

    results = []

    for file in files:
        pdf_path = inputs / file
        pages = read_pages(pdf_path)
        examples = [e for e in gold["examples"] if e["file"] == file]
        occurrences = validate_examples(examples, pages, file)
        exclusions = [e for e in gold["excluded_pages"] if e["file"] == file]
        scan_pages = [p for p, data in pages.items() if data["scanned"]]

        if sorted(e["page"] for e in exclusions) != scan_pages:
            raise ValueError("Lista paginilor scanate nu corespunde: " + file)

        baseline = extract_plain_chunks(pdf_path, chunk_size=LIMIT)
        layout, flagged = extract_layout_chunks(pdf_path, chunk_size=LIMIT)

        methods = [
            score_method(examples, baseline, "baseline", pages, file, occurrences),
            score_method(examples, layout, "layout_aware", pages, file, occurrences)
        ]

        results.append({
            "file": file,
            "pdf_sha256": hashlib.sha256(pdf_path.read_bytes()).hexdigest(),
            "page_count": len(pages),
            "scanned_pages": scan_pages,
            "layout_flagged_pages": flagged,
            "excluded_pages": exclusions,
            "methods": methods
        })

    aggregate = {}

    for method in JOIN_RULES:
        details = [
            detail for document in results
            for group in document["methods"] if group["method"] == method
            for detail in group["details"]
        ]
        aggregate[method] = {
            "all_references": summarize(details),
            "eligible_single_chunk": summarize([
                d for d in details if d["eligible_single_chunk"]
            ]),
            "overlength_references": summarize([
                d for d in details if not d["eligible_single_chunk"]
            ])
        }

    report = {
        "limit_chars": LIMIT,
        "gold_path": "student_c/gold/chunking_examples.json",
        "gold_sha256": hashlib.sha256(gold_path.read_bytes()).hexdigest(),
        "pymupdf_version": pymupdf.VersionBind,
        "join_rules": JOIN_RULES,
        "results": results,
        "aggregate": aggregate
    }

    output_path = ROOT / "results" / "chunking_scores.json"
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, ensure_ascii=False)

    for document in results:
        for group in document["methods"]:
            all_refs = group["all_references"]
            eligible = group["eligible_single_chunk"]
            size = group["size"]
            print(document["file"], group["method"],
                  f"coverage {all_refs['covered']}/{all_refs['total']}",
                  f"intact {eligible['intact']}/{eligible['total']}",
                  f"fragmented {eligible['fragmented']}/{eligible['total']}",
                  f"size {size['compliant']}/{size['total_chunks']}")

    print("Rezultate salvate in:", output_path)


if __name__ == "__main__":
    evaluate()
