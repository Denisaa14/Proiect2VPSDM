"""Faults in native citation fields required by the handout schema."""
from src.citation_scorer import score_citation


def test_missing_page_and_conflicting_metadata():
    section = {"id": "1", "title": "Overview", "page": 1, "end_page": 1}
    pages = {1: {"text": "CTRL 0x10 RW", "scanned": False, "rotated": False}}
    for fault in ("missing_page", "object_page", "pdf_line"):
        source = {"file": "test.pdf", "page": 1, "section": "1", "quote": "CTRL 0x10 RW"}
        record = {"id": "C1", "source_kind": "native_chunk",
                  "container_file": "test.pdf", "file": "test.pdf",
                  "pages": [1], "section": "1", "object_quote": "CTRL 0x10 RW",
                  "source": source}
        if fault == "missing_page":
            source.pop("page")
            expected = "incomplete"
            check = "page"
        elif fault == "object_page":
            # Use a nonmatching page; do not make a positive section claim.
            record["pages"] = [2]
            expected = "incorrect"
            check = "object_page"
        else:
            source["line"] = 10
            expected = "incorrect"
            check = "pdf_line"
        # Empty anchors mean section membership cannot be claimed automatically.
        result = score_citation(record, "test.pdf", pages, [section], {1: []}, {1: []})
        assert result["checks"][check] == expected
        assert result["source_text_status"] == expected
        assert result["citation_status"] != "validated"
