import pymupdf

from src.citation_scorer import (
    normalize, read_pages, section_anchors, score_citation,
    chunk_records, table_records, summarize
)

def make_pdf(tmp_path):
    path = tmp_path / "test.pdf"

    with pymupdf.open() as document:
        page = document.new_page()
        page.insert_text((50, 50), "1 Overview")
        page.insert_text((50, 80), "CTRL 0x10 RW")
        page.insert_text((50, 110), "Shared text")
        page.insert_text((50, 150), "2 Interface")
        page.insert_text((50, 180), "LOAD 0x20 RO")
        page.insert_text((50, 210), "Shared text")
        page = document.new_page()
        page.insert_text((50, 50), "3 Other")
        page.insert_text((50, 80), "Other page")
        document.save(path)

    return read_pages(path)


def make_sections():
    return [
        {"id": "1", "title": "Overview", "page": 1, "end_page": 1},
        {"id": "2", "title": "Interface", "page": 1, "end_page": 1},
        {"id": "3", "title": "Other", "page": 2, "end_page": 2}
    ]


def make_record():
    return {
        "id": "C001",
        "source_kind": "native_chunk",
        "container_file": "test.pdf",
        "file": "test.pdf",
        "pages": [1],
        "section": "1",
        "object_quote": "CTRL 0x10 RW",
        "source": {
            "file": "test.pdf",
            "page": 1,
            "section": "1",
            "quote": "CTRL 0x10 RW"
        }
    }


def evaluate(record, pages, sections=None):
    if sections is None:
        sections = make_sections()

    anchors, unresolved = section_anchors(sections, pages)

    return score_citation(record, "test.pdf", pages, sections,
                          anchors, unresolved)


def test_normalization():
    assert normalize("  CTRL\n0x10\tRW ") == "CTRL 0x10 RW"
    assert normalize("0x10") != normalize("0X10")
    assert normalize("RW") != normalize("rw")


def test_correct_citation(tmp_path):
    record = make_record()
    record["source"]["quote"] = "CTRL\n0x10  RW"
    result = evaluate(record, make_pdf(tmp_path))

    assert result["source_text_status"] == "validated"
    assert result["citation_status"] == "validated"
    assert result["section_evidence"]["observed_sections"] == ["1"]


def test_wrong_document(tmp_path):
    record = make_record()
    record["source"]["file"] = "gpio.pdf"

    result = evaluate(record, make_pdf(tmp_path))

    assert result["checks"]["document"] == "incorrect"
    assert result["checks"]["object_file"] == "incorrect"
    assert result["source_text_status"] == "incorrect"


def test_wrong_page(tmp_path):
    pages = make_pdf(tmp_path)
    record = make_record()
    record["source"]["page"] = 2
    record["pages"] = [2]

    result = evaluate(record, pages)

    assert result["checks"]["page"] == "validated"
    assert result["checks"]["quote"] == "incorrect"
    assert result["source_text_status"] == "incorrect"

    record["source"]["page"] = 3
    result = evaluate(record, pages)

    assert result["checks"]["page"] == "incorrect"


def test_nonexistent_quote(tmp_path):
    record = make_record()
    record["source"]["quote"] = "CTRL 0x11 RW"
    record["object_quote"] = "CTRL 0x11 RW"

    result = evaluate(record, make_pdf(tmp_path))

    assert result["checks"]["quote"] == "incorrect"
    assert result["quote_found"] is False
    assert result["citation_status"] == "incorrect"


def test_wrong_section_same_page(tmp_path):
    record = make_record()
    record["section"] = "2"
    record["source"]["section"] = "2"

    result = evaluate(record, make_pdf(tmp_path))

    assert result["source_text_status"] == "validated"
    assert result["checks"]["section_exists"] == "validated"
    assert result["checks"]["section_page_range"] == "validated"
    assert result["checks"]["section_membership"] == "incorrect"
    assert result["citation_status"] == "incorrect"


def test_wrong_section_range(tmp_path):
    record = make_record()
    record["section"] = "3"
    record["source"]["section"] = "3"

    result = evaluate(record, make_pdf(tmp_path))

    assert result["checks"]["section_page_range"] == "incorrect"
    assert result["source_text_status"] == "validated"
    assert result["citation_status"] == "incorrect"


def test_metadata_mismatch(tmp_path):
    record = make_record()
    record["section"] = "2"
    record["object_quote"] = "CTRL 0x11 RW"

    result = evaluate(record, make_pdf(tmp_path))

    assert result["checks"]["object_section"] == "incorrect"
    assert result["checks"]["object_quote"] == "incorrect"
    assert result["source_text_status"] == "validated"
    assert result["citation_status"] == "incorrect"


def test_empty_source(tmp_path):
    record = make_record()
    record["source"] = None

    result = evaluate(record, make_pdf(tmp_path))

    assert result["source_text_status"] == "incomplete"
    assert result["citation_status"] == "incomplete"


def test_whitespace_quote(tmp_path):
    record = make_record()
    record["source"]["quote"] = " \n\t "

    result = evaluate(record, make_pdf(tmp_path))

    assert result["checks"]["quote"] == "incomplete"
    assert result["source_text_status"] == "incomplete"


def test_manual_transcription(tmp_path):
    record = make_record()
    record["manual"] = True

    result = evaluate(record, make_pdf(tmp_path))

    assert result["quote_found"] is True
    assert result["source_text_status"] == "unverified"
    assert result["citation_status"] == "unverified"


def test_scanned_page(tmp_path):
    path = tmp_path / "scan.pdf"

    with pymupdf.open() as pdf:
        page = pdf.new_page()
        pix = pymupdf.Pixmap(pymupdf.csRGB, (0, 0, 10, 10), False)
        pix.clear_with(255)
        page.insert_image(pymupdf.Rect(10, 10, 100, 100), pixmap=pix)
        pdf.save(path)

    result = evaluate(make_record(), read_pages(path), make_sections()[:1])

    assert result["scanned_page"] is True
    assert result["source_text_status"] == "unverified"
    assert result["citation_status"] == "unverified"


def test_chunk_without_section(tmp_path):
    record = next(chunk_records([
        {"id": "C1", "file": "test.pdf", "page": 1,
         "text": "CTRL 0x10 RW"}
    ], "test.pdf"))

    result = evaluate(record, make_pdf(tmp_path))

    assert result["source_text_status"] == "validated"
    assert result["citation_status"] == "incomplete"
    assert "section" not in result["source"]


def test_ambiguous_quote(tmp_path):
    record = make_record()
    record["source"]["quote"] = record["object_quote"] = "Shared text"

    result = evaluate(record, make_pdf(tmp_path))

    assert result["source_text_status"] == "validated"
    assert result["checks"]["section_membership"] == "unverified"
    assert result["citation_status"] == "unverified"


def test_missing_section_index(tmp_path):
    record = make_record()

    result = evaluate(record, make_pdf(tmp_path), [])

    assert result["source_text_status"] == "validated"
    assert result["checks"]["section_exists"] == "incomplete"
    assert result["citation_status"] == "incomplete"


def test_inherited_cells(tmp_path):
    record = make_record()
    table = {
        "file": "test.pdf", "tables": [{
            "id": "T1", "file": "test.pdf", "section": "1",
            "pages": [1], "rows": [{
                "source": record["source"],
                "raw_cells": [None, "CTRL", "0x10", "RW"],
                "cells": ["REGISTER", "CTRL", "0x10", "RW"],
                "inherited_columns": [0]
            }]
        }]
    }

    result = evaluate(next(table_records(table)), make_pdf(tmp_path))

    assert result["checks"]["object_quote"] == "validated"
    assert result["checks"]["row_values_consistency"] == "validated"
    assert result["source_text_status"] == "validated"
    assert result["citation_status"] == "unverified"


def test_changed_row_value(tmp_path):
    record = make_record()
    record["source_kind"] = "table_row"
    record["raw_cells"] = ["CTRL", "0x10", "RW"]
    record["cells"] = ["CTRL", "0x11", "RW"]
    record["inherited_columns"] = []

    result = evaluate(record, make_pdf(tmp_path))

    assert result["source_text_status"] == "validated"
    assert result["checks"]["row_values_consistency"] == "incorrect"
    assert result["citation_status"] == "incorrect"


def test_rotated_page(tmp_path):
    path = tmp_path / "rotated.pdf"

    with pymupdf.open() as pdf:
        page = pdf.new_page()
        page.insert_text((100, 300), "CTRL 0x10 RW", rotate=90)
        pdf.save(path)

    pages = read_pages(path)
    record = make_record()
    result = evaluate(record, pages, make_sections()[:1])

    assert result["rotated_page"] is True
    assert result["source_text_status"] == "validated"
    assert result["citation_status"] == "unverified"

    record["source"]["quote"] = record["object_quote"] = "WR 01x0 LRTC"
    result = evaluate(record, pages, make_sections()[:1])

    assert result["source_text_status"] == "unverified"
    assert result["quote_found"] is False


def test_denominator():
    items = [
        {"citation_status": status}
        for status in ("validated", "incorrect", "incomplete", "unverified")
    ]

    result = summarize(items, "citation_status")

    assert result["total"] == 4
    assert result["accuracy"] == 0.25
    assert result["validated"] == result["incorrect"] == 1
    assert result["incomplete"] == result["unverified"] == 1
    assert summarize([], "citation_status")["accuracy"] is None

def test_partial_hex_value(tmp_path):
    record = make_record()

    record["source"]["quote"] = "CTRL 0x1"
    record["object_quote"] = "CTRL 0x1"

    result = evaluate(record, make_pdf(tmp_path))

    assert result["checks"]["quote"] == "incorrect"
    assert result["citation_status"] == "incorrect"

def test_partial_token_start(tmp_path):
    record = make_record()

    record["source"]["quote"] = "TRL 0x10"
    record["object_quote"] = "TRL 0x10"

    result = evaluate(record, make_pdf(tmp_path))

    assert result["checks"]["quote"] == "incorrect"

def test_partial_chunk_proxy(tmp_path):
    record = next(chunk_records([
        {
            "id": "C1",
            "file": "test.pdf",
            "page": 1,
            "text": "TRL 0x10"
        }
    ], "test.pdf"))

    result = evaluate(record, make_pdf(tmp_path))

    assert result["source_text_status"] == "validated"
    assert result["citation_status"] == "incomplete"