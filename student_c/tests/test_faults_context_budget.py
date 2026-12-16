from src.context_budget import (
    make_budget, estimate_tokens, score_chunk, score_chunks, summarize
)

def chunk(text, ident="C1"):
    return {"id": ident, "file": "test.pdf", "page": 1, "text": text}


def test_default_budget():
    budget = make_budget()

    assert budget == {
        "total_tokens": 2048,
        "instruction_metadata_tokens": 512,
        "response_tokens": 512,
        "evidence_tokens": 1024
    }


def test_custom_budget():
    assert make_budget(4096, 1024, 1024)["evidence_tokens"] == 2048


def test_invalid_configurations():
    for values in [
        (0, 0, 0), (-1, 0, 0), (2048, -1, 512),
        (2048, 512, -1), (1024, 512, 512), (1000, 512, 512),
        (2048.0, 512, 512), (True, 0, 0)
    ]:
        try:
            make_budget(*values)
        except ValueError:
            pass
        else:
            assert False, f"Buget invalid acceptat: {values}"


def test_below_both_limits():
    result = score_chunk(chunk("CTRL 0x10 RW"), make_budget())

    assert result["char_count"] == 12
    assert result["estimated_tokens"] == 12
    assert result["char_status"] == "within_limit"
    assert result["context_status"] == "within_budget"


def test_exact_character_limit():
    result = score_chunk(chunk("A" * 500), make_budget())

    assert result["char_count"] == 500
    assert result["char_status"] == "within_limit"
    assert result["excess_chars"] == 0


def test_over_character_limit_but_context_fits():
    result = score_chunk(chunk("A" * 501), make_budget())

    assert result["char_status"] == "over_limit"
    assert result["excess_chars"] == 1
    assert result["context_status"] == "within_budget"


def test_exact_context_limit():
    result = score_chunk(chunk("A" * 1024), make_budget())

    assert result["estimated_tokens"] == 1024
    assert result["context_status"] == "within_budget"
    assert result["estimated_total_with_reserves"] == 2048


def test_over_context_limit():
    result = score_chunk(chunk("A" * 1025), make_budget())

    assert result["context_status"] == "over_budget"
    assert result["excess_estimated_tokens"] == 1
    assert result["char_status"] == "over_limit"


def test_unicode_byte_estimate():
    assert estimate_tokens("é") == 2

    result = score_chunk(chunk("é" * 400), make_budget(700, 100, 100))

    assert result["char_count"] == 400
    assert result["utf8_bytes"] == 800
    assert result["estimated_tokens"] == 800
    assert result["char_status"] == "within_limit"
    assert result["context_status"] == "over_budget"


def test_whitespace_not_normalized():
    assert estimate_tokens(" A\n ") == 4


def test_empty_and_whitespace_chunks():
    for text in ("", "  \n\t "):
        result = score_chunk(chunk(text), make_budget())

        assert result["char_status"] == "invalid"
        assert result["context_status"] == "invalid"
        assert result["estimated_tokens"] == len(text.encode("utf-8"))


def test_missing_or_non_string_text():
    for item in ({}, chunk(None), chunk(42)):
        result = score_chunk(item, make_budget())

        assert result["char_count"] is None
        assert result["estimated_tokens"] is None
        assert result["char_status"] == "invalid"
        assert result["context_status"] == "invalid"


def test_invalid_estimator_input():
    try:
        estimate_tokens(None)
    except ValueError:
        pass
    else:
        assert False, "Estimatorul a acceptat o valoare care nu este text"


def test_summary_denominators_and_violations():
    details = [
        score_chunk(chunk("A" * 500, "C1"), make_budget()),
        score_chunk(chunk("A" * 600, "C2"), make_budget()),
        score_chunk(chunk("A" * 1100, "C3"), make_budget()),
        score_chunk(chunk("", "C4"), make_budget())
    ]

    summary = summarize(details)

    assert summary["total_chunks"] == 4
    assert summary["invalid_count"] == 1
    assert summary["characters"]["compliant"] == 1
    assert summary["characters"]["noncompliant"] == 3
    assert summary["characters"]["over_limit"] == 2
    assert summary["characters"]["max"] == 1100
    assert summary["characters"]["mean"] == 550
    assert summary["estimated_context"]["compliant"] == 2
    assert summary["estimated_context"]["noncompliant"] == 2
    assert summary["estimated_context"]["over_budget"] == 1
    assert summary["estimated_context"]["violations"][0]["id"] == "C3"


def test_empty_group():
    result = summarize([])

    assert result["total_chunks"] == 0
    assert result["estimated_context"]["max"] is None
    assert result["estimated_context"]["mean"] is None
    assert result["estimated_context"]["compliance_rate"] is None


def test_student_a_id_and_limit_role():
    result = score_chunks([
        {"chunk_id": "C-002", "file": "test.pdf", "page": 2,
         "section": "1", "text": "B" * 555, "char_count": 555}
    ], make_budget(), "student_a", "saved")

    assert result["character_limit_role"] == "comparative_reference_only"
    assert result["details"][0]["id"] == "C-002"
    assert result["summary"]["characters"]["over_limit"] == 1
    assert result["summary"]["estimated_context"]["compliant"] == 1
