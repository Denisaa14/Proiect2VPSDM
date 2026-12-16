"""Regression and fault-injection tests for report centralization."""
import csv
import json
import shutil
from pathlib import Path
from src.eval_compare import REPORTS, collect_rows, ratio, write_csv

RESULTS = Path(__file__).resolve().parents[1] / "results"

def stage_reports(tmp_path):
    for name in REPORTS:
        shutil.copy2(RESULTS / name, tmp_path / name)
    return tmp_path


def expect_error(function, error_type):
    try:
        function()
    except error_type:
        return
    raise AssertionError(f"Expected {error_type.__name__}")


def test_ratio_inconsistent():
    expect_error(lambda: ratio(5, 4), ValueError)
    expect_error(lambda: ratio(1, 2, 1.0), ValueError)
    expect_error(lambda: ratio(None, 2, 1.0), ValueError)
    assert ratio(0, 0) is None
    assert ratio(None, 10) is None
    assert ratio(2, 4, 0.5) == 0.5


def test_missing_report(tmp_path):
    stage_reports(tmp_path)
    (tmp_path / REPORTS[-1]).unlink()
    expect_error(lambda: collect_rows(tmp_path), FileNotFoundError)


def test_duplicate_table(tmp_path):
    stage_reports(tmp_path)
    path = tmp_path / "table_scores.json"
    d = json.loads(path.read_text(encoding="utf-8-sig"))
    d["results"].append(d["results"][0])
    path.write_text(json.dumps(d), encoding="utf-8")
    expect_error(lambda: collect_rows(tmp_path), ValueError)


def test_unresolved_table_not_zero(tmp_path):
    stage_reports(tmp_path)
    path = tmp_path / "table_scores.json"
    d = json.loads(path.read_text(encoding="utf-8-sig"))
    t = d["results"][0]
    t["alignment"]["status"] = "ambiguous_start"
    t["score"] = None
    path.write_text(json.dumps(d), encoding="utf-8")
    matching = [r for r in collect_rows(tmp_path)
                if r["document"] == t["file"] and r["method"] == t["method"]
                and r["metric"] == "gold_cell_accuracy"]
    assert len(matching) == 1
    row = matching[0]
    assert row["component"] == "student_b"
    assert row["value"] is None and row["numerator"] is None
    assert row["denominator"] == t["gold_cells"]
    assert row["status"] == "unresolved_alignment"


def test_wrong_context_configuration(tmp_path):
    stage_reports(tmp_path)
    shutil.copy2(tmp_path / "context_budget.json",
                 tmp_path / "context_budget_512.json")
    expect_error(lambda: collect_rows(tmp_path), ValueError)


def test_missing_citation_group(tmp_path):
    stage_reports(tmp_path)
    path = tmp_path / "citation_scores.json"
    d = json.loads(path.read_text(encoding="utf-8-sig"))
    d["results"][0]["groups"].pop()
    path.write_text(json.dumps(d), encoding="utf-8")
    expect_error(lambda: collect_rows(tmp_path), ValueError)


def test_csv_reproducible_and_scoped(tmp_path):
    stage_reports(tmp_path)
    rows = write_csv(tmp_path)
    output = tmp_path / "eval_m2.csv"
    first = output.read_bytes()
    write_csv(tmp_path)
    assert output.read_bytes() == first
    with output.open(encoding="utf-8", newline="") as file:
        assert len(list(csv.DictReader(file))) == len(rows)
    assert all(r["component"] == "student_b" for r in rows
               if r["metric"] == "gold_cell_accuracy")
    assert {r["scope"] for r in rows
            if r["metric"] == "estimated_token_limit_compliance"} == {
                "context_1024", "context_512"
            }
    assert all(r["source_file"].startswith("student_c/results/") for r in rows)
