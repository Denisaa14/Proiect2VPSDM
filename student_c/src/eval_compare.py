"""Centralize Student C's M2 reports without rerunning extractors."""
import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIELDS = (
    "document", "component", "method", "scope", "metric", "numerator",
    "denominator", "value", "unit", "status", "limit", "source_file"
)
DOCUMENTS = {
    "tmr_datasheet_rev0.9_draft.pdf", "gpio_datasheet_v0.4.pdf",
    "skb_architecture_spec_1.0.pdf"
}
REPORTS = (
    "m2_check_text_score.json", "table_scores.json", "citation_scores.json",
    "chunking_scores.json", "context_budget.json", "context_budget_512.json"
)


def read_report(results, name):
    return json.loads((results / name).read_text(encoding="utf-8-sig"))


def ratio(numerator, denominator, reported=None):
    """No invented zero when the denominator is zero or the score is unknown."""
    if type(denominator) is not int or denominator < 0:
        raise ValueError(f"Invalid denominator: {denominator}")
    if numerator is None:
        if reported is not None:
            raise ValueError("Reported rate without numerator")
        return None
    if type(numerator) is not int or not 0 <= numerator <= denominator:
        raise ValueError(f"Invalid ratio: {numerator}/{denominator}")
    value = numerator / denominator if denominator else None
    if reported is not None and (
        value is None or not math.isclose(value, reported, abs_tol=1e-12)
    ):
        raise ValueError(f"Rate contradicts counts: {reported} vs {value}")
    return value


def check_groups(report, expected):
    if {d["file"] for d in report["results"]} != DOCUMENTS:
        raise ValueError("Missing or unexpected document")
    for d in report["results"]:
        keys = {(g["component"], g["method"]) for g in d["groups"]}
        if keys != expected or len(d["groups"]) != len(expected):
            raise ValueError(f"Missing, duplicate or unexpected group: {d['file']}")


def collect_rows(results):
    rows = []
    keys = set()

    def add(doc, component, method, scope, metric, source, value=None,
            numerator=None, denominator=None, unit="count", status="measured",
            limit=None):
        key = (doc, component, method, scope, metric)
        if key in keys:
            raise ValueError(f"Duplicate metric: {key}")
        keys.add(key)
        rows.append(dict(zip(FIELDS, (
            *key, numerator, denominator, value, unit, status, limit,
            f"student_c/results/{source}"
        ))))

    def rate(group, metric, n, d, reported=None, limit=None,
             status="measured"):
        value = ratio(n, d, reported)
        if value is None and status in ("measured", "estimated"):
            status = "not_evaluated" if n is None else "no_data"
        add(*group, metric, source, value, n, d, "fraction", status, limit)

    def scalar(group, metric, value, unit="count", limit=None, status="measured"):
        add(*group, metric, source, value=value, unit=unit,
            status=status if value is not None else "no_data", limit=limit)

    source = REPORTS[0]
    seed = read_report(results, source)
    doc = seed["file"]
    for method in ("baseline", "layout_aware"):
        s = seed[method]
        rate((doc, "student_c", method, "seed"), seed["metric"],
             s["passed_checks"], s["total_checks"], s["match_rate"])
    structured = seed["structured"]
    if structured.get("status") == "not_evaluated":
        raise ValueError("Missing A/B seed outputs; regenerate them first")
    for component, field in (("student_a", "sections"), ("student_b", "tables")):
        s = structured[field]
        rate((doc, component, "saved", "seed"), f"seed_{field}_match",
             s["passed_checks"], s["total_checks"], s["match_rate"])
    s = structured["chunk_reference_consistency"]
    rate((doc, "student_a", "saved", "seed"), "internal_chunk_reference_consistency",
         s["valid"], s["total"])
    scalar((doc, "integration_ab", "saved", "seed"),
           "unresolved_table_section_links", len(structured["unresolved_table_section_links"]))

    source = REPORTS[1]
    tables = read_report(results, source)
    # Combine only cells from disjoint gold tables in the same document/method.
    grouped = {}
    seen = set()
    for t in tables["results"]:
        key = (t["file"], t["method"], t["table_id"])
        if key in seen:
            raise ValueError(f"Duplicate gold table: {key}")
        seen.add(key)
        grouped.setdefault(key[:2], []).append(t)
    if set(grouped) != {(doc, method) for doc in DOCUMENTS
                        for method in ("baseline", "improved")}:
        raise ValueError("Missing or unexpected table document/method")
    for doc in DOCUMENTS:
        gold_keys = lambda method: {t["table_id"]: t["gold_cells"]
                                    for t in grouped[doc, method]}
        if gold_keys("baseline") != gold_keys("improved"):
            raise ValueError(f"Different table gold sets: {doc}")
    for (doc, method), items in grouped.items():
        group = (doc, "student_b", method, "gold_tables")
        total = sum(t["gold_cells"] for t in items)
        if any(t["score"] is None for t in items):
            # Unknown alignment is not a measured zero or a dropped gold table.
            rate(group, tables["metric"], None, total, status="unresolved_alignment")
            for metric in ("incorrect_cell_rate", "missing_cell_rate"):
                rate(group, metric, None, total, status="unresolved_alignment")
            add(*group, "extra_cells", source, unit="cells", status="unresolved_alignment")
            continue
        scores = [t["score"] for t in items]
        for t, s in zip(items, scores):
            if s["total"] != t["gold_cells"] or sum(
                s[k] for k in ("correct", "incorrect", "missing")
            ) != s["total"]:
                raise ValueError(f"Inconsistent table counts: {t['table_id']}")
            ratio(s["correct"], s["total"], s["accuracy"])
        rate(group, tables["metric"], sum(s["correct"] for s in scores), total)
        for k in ("incorrect", "missing"):
            rate(group, f"{k}_cell_rate", sum(s[k] for s in scores), total)
        scalar(group, "extra_cells", sum(s["extra"] for s in scores), "cells")

    source = REPORTS[2]
    citations = read_report(results, source)
    expected_citation = {("student_c", "baseline"), ("student_c", "layout_aware"),
                         ("student_a", "saved"), ("student_b", "baseline"),
                         ("student_b", "improved")}
    check_groups(citations, expected_citation)
    for document in citations["results"]:
        for g in document["groups"]:
            group = (document["file"], g["component"], g["method"], "emitted_units")
            for metric in ("source_text_accuracy", "citation_accuracy"):
                s = g[metric]
                if sum(s[k] for k in ("validated", "incorrect", "incomplete", "unverified")) != s["total"]:
                    raise ValueError("Inconsistent citation status counts")
                rate(group, metric, s["validated"], s["total"], s["accuracy"])
                for status in ("incorrect", "incomplete", "unverified"):
                    rate(group, f"{metric}_{status}_rate", s[status], s["total"])

    source = REPORTS[3]
    chunking = read_report(results, source)
    if {d["file"] for d in chunking["results"]} != DOCUMENTS:
        raise ValueError("Missing or unexpected chunking document")
    for document in chunking["results"]:
        if {g["method"] for g in document["methods"]} != {"baseline", "layout_aware"}:
            raise ValueError("Missing or unexpected chunking method")
        for g in document["methods"]:
            for scope in ("all_references", "eligible_single_chunk", "overlength_references"):
                group = (document["file"], "student_c", g["method"], scope)
                s = g[scope]
                if s["intact"] + s["fragmented"] + s["absent"] != s["total"] or s["covered"] != s["intact"] + s["fragmented"]:
                    raise ValueError("Inconsistent reference counts")
                for metric, count in (("coverage_rate", "covered"), ("intact_rate", "intact"),
                                      ("fragmentation_rate", "fragmented"), ("absence_rate", "absent")):
                    rate(group, metric, s[count], s["total"], s[metric])
            s = g["size"]
            rate((document["file"], "student_c", g["method"], "chunking_size"),
                 "character_limit_compliance", s["compliant"], s["total_chunks"],
                 s["compliance_rate"], s["limit"])

    def context_group(doc, g, budget, include_chars=True):
        summary = g["summary"]
        group = (doc, g["component"], g["method"], f"context_{budget}")
        total = summary["total_chunks"]
        scalar(group, "invalid_chunks", summary["invalid_count"], "chunks")
        for key, prefix, unit, limit, over in (
            ("characters", "character", "characters", summary["characters"]["limit"], "over_limit"),
            ("estimated_context", "estimated_token", "estimated_tokens", budget, "over_budget")
        ):
            if key == "characters" and not include_chars:
                continue
            s = summary[key]
            name = prefix + "_limit_compliance"
            if key == "characters" and g["character_limit_role"] == "comparative_reference_only":
                name = "character_500_reference_compliance"
            status = "estimated" if key == "estimated_context" else "measured"
            rate(group, name, s["compliant"], total, s["compliance_rate"], limit, status)
            scalar(group, prefix + "_over_limit", s[over], "chunks", limit, status)
            scalar(group, prefix + "_max", s["max"], unit, limit, status)
            # Means use only the measurements included by the evaluator.
            detail_key = "char_count" if key == "characters" else "estimated_tokens"
            values = [d[detail_key] for d in g["details"] if d[detail_key] is not None]
            if len(values) != s["measured_count"]:
                raise ValueError("Inconsistent context measurement count")
            if values and not math.isclose(sum(values) / len(values), s["mean"], abs_tol=1e-9):
                raise ValueError("Inconsistent context mean")
            add(*group, prefix + "_mean", source, s["mean"],
                sum(values), len(values), unit,
                status if values else "no_data", limit)

    for source in REPORTS[4:]:
        context = read_report(results, source)
        check_groups(context, {("student_c", "baseline"), ("student_c", "layout_aware"),
                               ("student_a", "saved")})
        budget = context["budget"]["evidence_tokens"]
        if budget != (1024 if source == REPORTS[4] else 512):
            raise ValueError(f"Unexpected evidence budget in {source}")
        config = context["budget"]
        if config["total_tokens"] - config["instruction_metadata_tokens"] - config["response_tokens"] != budget:
            raise ValueError("Invalid context configuration")
        for document in context["results"]:
            for g in document["groups"]:
                context_group(document["file"], g, budget,
                              include_chars=(source == REPORTS[4]))
        for experiment in context["synthetic_experiment"]:
            for g in experiment["methods"]:
                context_group(f"synthetic_word_{experiment['source_chars']}_chars",
                              g, budget,
                              include_chars=(source == REPORTS[4]))
    return sorted(rows, key=lambda row: tuple(row[k] for k in FIELDS[:5]))


def write_csv(results):
    rows = collect_rows(results)
    output = results / "eval_m2.csv"
    with output.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    return rows


if __name__ == "__main__":
    rows = write_csv(ROOT / "results")
    print(f"{len(rows)} metric rows -> results/eval_m2.csv")
