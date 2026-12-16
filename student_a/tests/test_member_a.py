"""One-command M1 test suite for Member A (T02 PDF Whisperer)."""

from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest

from member_a.json_validator import validate_file
from member_a.extract import extract_pdf

STUDENT_A_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = STUDENT_A_DIR.parent
SCHEMA_PATH = STUDENT_A_DIR / "member_a" / "t02_common.schema.json"
INPUTS_DIR = REPO_ROOT / "shared" / "handouts" / "inputs"
GOLD_DIR = STUDENT_A_DIR / "member_a" / "gold"
GPIO_PDF = INPUTS_DIR / "gpio_datasheet_v0.4.pdf"

@pytest.fixture(scope="session")
def schema() -> dict:
    return json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


@pytest.fixture(scope="session")
def gpio_extracted(tmp_path_factory: pytest.TempPathFactory) -> tuple[dict, Path]:
    data = extract_pdf(GPIO_PDF)
    out_path = tmp_path_factory.mktemp("member_a_out") / "gpio_datasheet_v0.4.json"
    out_path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return data, out_path


def test_three_hand_labelled_gold_examples_pass(schema: dict) -> None:
    gold_files = sorted(GOLD_DIR.glob("*.json"))
    assert len(gold_files) >= 3, f"Expected at least 3 gold examples in {GOLD_DIR}"
    for gf in gold_files:
        errs = validate_file(gf, schema, INPUTS_DIR)
        assert errs == [], f"{gf.name} failed validation:\n" + "\n".join(errs)


def test_live_extraction_passes_schema_and_traceability(
    schema: dict, gpio_extracted: tuple[dict, Path]
) -> None:
    data, out_path = gpio_extracted
    errs = validate_file(out_path, schema, INPUTS_DIR)
    assert errs == [], "Live extractor output failed validation:\n" + "\n".join(errs)
    assert len(data["chunks"]) > 0


def test_100_percent_chunks_have_valid_page_and_section(
    gpio_extracted: tuple[dict, Path],
) -> None:
    data, _ = gpio_extracted
    section_ids = {s["id"] for s in data["sections"]}
    for chunk in data["chunks"]:
        assert 1 <= chunk["page"] <= data["page_count"]
        assert chunk["section"] in section_ids, f"Invalid section on {chunk['chunk_id']}"


def test_section_tree_hierarchy_and_rotated_page_flag(
    gpio_extracted: tuple[dict, Path],
) -> None:
    data, _ = gpio_extracted
    by_id = {s["id"]: s for s in data["sections"]}

    # Top-level sections present
    for expected in ("1", "3", "4", "5"):
        assert expected in by_id, f"Missing top-level section {expected}"

    # Nested subsections linked to parent "5"
    nested = [s for s in data["sections"] if s["parent_id"] == "5"]
    assert len(nested) >= 1, "Expected nested subsections under section 5"

    # Page 5 rotated table flagged instead of silently dropped
    p5_flags = [f for f in data["flags"] if f["page"] == 5]
    assert any(f["type"] == "rotated_table" for f in p5_flags), "Page 5 rotated table not flagged"


def test_validator_catches_faults(
    schema: dict, gpio_extracted: tuple[dict, Path], tmp_path: Path
) -> None:
    """Prove our checks actually fire when a quote or section ID is corrupted."""
    data, _ = gpio_extracted

    # Fault 1: fabricated quote not in the PDF
    bad_quote = copy.deepcopy(data)
    bad_quote["chunks"][0]["source"]["quote"] = "This fabricated sentence is not in the datasheet."
    p1 = tmp_path / "bad_quote.json"
    p1.write_text(json.dumps(bad_quote), encoding="utf-8")
    assert any("[quote" in e for e in validate_file(p1, schema, INPUTS_DIR))

    # Fault 2: unknown section ID
    bad_sec = copy.deepcopy(data)
    bad_sec["chunks"][0]["section"] = "99.9"
    bad_sec["chunks"][0]["source"]["section"] = "99.9"
    p2 = tmp_path / "bad_section.json"
    p2.write_text(json.dumps(bad_sec), encoding="utf-8")
    assert any("unknown section" in e for e in validate_file(p2, schema, INPUTS_DIR))

def test_tmr_extracts_rev_section_and_scan_flag(schema: dict, tmp_path: Path) -> None:
    tmr_pdf = INPUTS_DIR / "tmr_datasheet_rev0.9_draft.pdf"
    data = extract_pdf(tmr_pdf)
    out_path = tmp_path / "tmr_datasheet_rev0.9_draft.json"
    out_path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

    assert validate_file(out_path, schema, INPUTS_DIR) == []
    by_id = {s["id"]: s for s in data["sections"]}
    assert "rev" in by_id and by_id["rev"]["page"] == 1
    assert any(f["page"] == 5 and f["type"] == "scan" for f in data["flags"])

def test_split_table_pages_extend_section_end_page(gpio_extracted: tuple[dict, Path]) -> None:
    gpio_data, _ = gpio_extracted
    gpio_sec4 = next(s for s in gpio_data["sections"] if s["id"] == "4")
    assert (gpio_sec4["page"], gpio_sec4["end_page"]) == (2, 3)

    tmr_data = extract_pdf(INPUTS_DIR / "tmr_datasheet_rev0.9_draft.pdf")
    tmr_sec4 = next(s for s in tmr_data["sections"] if s["id"] == "4")
    assert (tmr_sec4["page"], tmr_sec4["end_page"]) == (3, 4)