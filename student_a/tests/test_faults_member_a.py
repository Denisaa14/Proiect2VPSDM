"""M2 fault-injection tests: prove every Member A validation check fires on broken input."""

from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest

from member_a.extract import extract_pdf
from member_a.json_validator import validate_file

STUDENT_A_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = STUDENT_A_DIR.parent
SCHEMA_PATH = STUDENT_A_DIR / "member_a" / "t02_common.schema.json"
INPUTS_DIR = REPO_ROOT / "shared" / "handouts" / "inputs"
TRANSCRIPTIONS_DIR = STUDENT_A_DIR / "member_a" / "data" / "transcriptions"
TMR_PDF = INPUTS_DIR / "tmr_datasheet_rev0.9_draft.pdf"


@pytest.fixture(scope="session")
def schema() -> dict:
    return json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


@pytest.fixture(scope="session")
def clean_tmr_data() -> dict:
    return extract_pdf(TMR_PDF, transcriptions_dir=TRANSCRIPTIONS_DIR)


def _run_fault(data: dict, schema: dict, tmp_path: Path, name: str) -> list[str]:
    p = tmp_path / f"{name}.json"
    p.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return validate_file(p, schema, INPUTS_DIR)


def test_clean_all_three_pdfs_pass_validation(schema: dict, tmp_path: Path) -> None:
    """Baseline sanity check: TMR (with transcription), GPIO, and SKB all pass cleanly."""
    cases = [
        ("tmr_datasheet_rev0.9_draft.pdf", TRANSCRIPTIONS_DIR),
        ("gpio_datasheet_v0.4.pdf", None),
        ("skb_architecture_spec_1.0.pdf", None),
    ]
    for pdf_name, t_dir in cases:
        data = extract_pdf(INPUTS_DIR / pdf_name, transcriptions_dir=t_dir)
        errs = _run_fault(data, schema, tmp_path, f"clean_{pdf_name}")
        assert errs == [], f"{pdf_name} failed clean validation:\n" + "\n".join(errs)


def test_fault_chunk_missing_page(clean_tmr_data: dict, schema: dict, tmp_path: Path) -> None:
    bad = copy.deepcopy(clean_tmr_data)
    del bad["chunks"][0]["page"]
    errs = _run_fault(bad, schema, tmp_path, "missing_page")
    assert any("page" in e.lower() for e in errs), f"Expected page error, got: {errs}"


def test_fault_chunk_page_out_of_range(clean_tmr_data: dict, schema: dict, tmp_path: Path) -> None:
    bad = copy.deepcopy(clean_tmr_data)
    bad["chunks"][0]["page"] = 99
    bad["chunks"][0]["source"]["page"] = 99
    errs = _run_fault(bad, schema, tmp_path, "page_out_of_range")
    assert any("page" in e.lower() for e in errs), f"Expected out-of-range page error, got: {errs}"


def test_fault_chunk_missing_section(clean_tmr_data: dict, schema: dict, tmp_path: Path) -> None:
    bad = copy.deepcopy(clean_tmr_data)
    bad["chunks"][0]["section"] = None
    bad["chunks"][0]["source"]["section"] = None
    errs = _run_fault(bad, schema, tmp_path, "missing_section")
    assert any("section" in e.lower() for e in errs), f"Expected missing section error, got: {errs}"


def test_fault_chunk_unknown_section(clean_tmr_data: dict, schema: dict, tmp_path: Path) -> None:
    bad = copy.deepcopy(clean_tmr_data)
    bad["chunks"][0]["section"] = "99.9"
    bad["chunks"][0]["source"]["section"] = "99.9"
    errs = _run_fault(bad, schema, tmp_path, "unknown_section")
    assert any("unknown section" in e for e in errs), f"Expected unknown section error, got: {errs}"


def test_fault_dangling_parent_section(clean_tmr_data: dict, schema: dict, tmp_path: Path) -> None:
    bad = copy.deepcopy(clean_tmr_data)
    bad["sections"][0]["parent_id"] = "88"
    errs = _run_fault(bad, schema, tmp_path, "dangling_parent")
    assert any("[tree]" in e for e in errs), f"Expected tree error, got: {errs}"


def test_fault_char_count_mismatch(clean_tmr_data: dict, schema: dict, tmp_path: Path) -> None:
    bad = copy.deepcopy(clean_tmr_data)
    bad["chunks"][0]["char_count"] += 5
    errs = _run_fault(bad, schema, tmp_path, "bad_char_count")
    assert any("char_count" in e for e in errs), f"Expected char_count error, got: {errs}"


def test_fault_fabricated_quote(clean_tmr_data: dict, schema: dict, tmp_path: Path) -> None:
    bad = copy.deepcopy(clean_tmr_data)
    bad["chunks"][0]["source"]["quote"] = "Fabricated datasheet requirement not on this page."
    errs = _run_fault(bad, schema, tmp_path, "bad_quote")
    assert any("[quote" in e for e in errs), f"Expected quote error, got: {errs}"


def test_fault_leaked_header_or_footer(clean_tmr_data: dict, schema: dict, tmp_path: Path) -> None:
    bad = copy.deepcopy(clean_tmr_data)
    header = "TMR-Lite datasheet | rev 0.9 DRAFT | internal"
    bad["chunks"][0]["text"] = header
    bad["chunks"][0]["char_count"] = len(header)
    bad["chunks"][0]["source"]["quote"] = header
    errs = _run_fault(bad, schema, tmp_path, "leaked_header")
    assert any("[header/footer" in e for e in errs), f"Expected header/footer error, got: {errs}"


def test_fault_manual_transcription_on_non_scanned_page(
    clean_tmr_data: dict, schema: dict, tmp_path: Path
) -> None:
    bad = copy.deepcopy(clean_tmr_data)
    p2_chunk = next(c for c in bad["chunks"] if c["page"] == 2)
    p2_chunk["origin"] = "manual_transcription"
    p2_chunk["bbox"] = None
    errs = _run_fault(bad, schema, tmp_path, "fake_transcription")
    assert any("[transcription" in e for e in errs), f"Expected transcription guard error, got: {errs}"