from src.chunking_scorer import (
    normalize, score_reference, summarize, score_size, validate_examples
)


def example(text, page=2):
    return {
        "id": "G1", "file": "test.pdf", "page": page,
        "category": "synthetic", "text": text
    }


def chunk(text, ident="C1", file="test.pdf", page=2):
    return {"id": ident, "file": file, "page": page, "text": text}


def test_normalization():
    assert normalize("  CTRL\n0x10  RW ") == "CTRL 0x10 RW"
    assert normalize("0x10") != normalize("0X10")


def test_intact():
    result = score_reference(example("CTRL 0x10"), [
        chunk("Register CTRL\n0x10 RW")
    ], "baseline")

    assert result["status"] == "intact"
    assert result["minimum_chunks"] == 1


def test_baseline_split_word():
    result = score_reference(example("PRESCALE_EN"), [
        chunk("CTRL.PRES", "C1"), chunk("CALE_EN is 1", "C2")
    ], "baseline")

    assert result["status"] == "fragmented"
    assert result["matching_chunk_ids"] == ["C1", "C2"]
    assert result["minimum_chunks"] == 2


def test_baseline_space_boundary():
    result = score_reference(example("CTRL RW"), [
        chunk("CTRL ", "C1"), chunk("RW", "C2")
    ], "baseline")

    assert result["status"] == "fragmented"


def test_layout_split_between_words():
    result = score_reference(example("CTRL 0x10 RW"), [
        chunk("CTRL", "C1"), chunk("0x10 RW", "C2")
    ], "layout_aware")

    assert result["status"] == "fragmented"
    assert result["minimum_chunks"] == 2


def test_layout_not_join_inside_word():
    result = score_reference(example("PRESCALE"), [
        chunk("PRES", "C1"), chunk("CALE", "C2")
    ], "layout_aware")

    assert result["status"] == "absent"


def test_absent():
    result = score_reference(example("PRESCALE"), [
        chunk("CTRL 0x10")
    ], "baseline")

    assert result["status"] == "absent"
    assert result["minimum_chunks"] is None
    assert result["longest_exact_token_run_if_absent"] == 0


def test_partially_present_not_fragmented():
    result = score_reference(example("CTRL RW 0x10"), [
        chunk("CTRL RW 0x11")
    ], "baseline")

    assert result["status"] == "absent"
    assert result["longest_exact_token_run_if_absent"] == 2


def test_wrong_document():
    result = score_reference(example("Overview"), [
        chunk("Overview", file="gpio.pdf")
    ], "baseline")

    assert result["status"] == "absent"


def test_wrong_page():
    result = score_reference(example("Overview"), [
        chunk("Overview", page=3)
    ], "baseline")

    assert result["status"] == "absent"


def test_no_cross_page_join():
    result = score_reference(example("CTRL RW"), [
        chunk("CTRL ", "C1"), chunk("RW", "C2", page=3)
    ], "baseline")

    assert result["status"] == "absent"


def test_no_cross_document_join():
    result = score_reference(example("CTRL RW"), [
        chunk("CTRL ", "C1"), chunk("RW", "C2", file="gpio.pdf")
    ], "baseline")

    assert result["status"] == "absent"


def test_no_skipping_chunks():
    result = score_reference(example("CTRL RW"), [
        chunk("CTRL ", "C1"), chunk("other ", "C2"), chunk("RW", "C3")
    ], "baseline")

    assert result["status"] == "absent"


def test_no_join_across_other_page():
    result = score_reference(example("CTRL RW"), [
        chunk("CTRL ", "C1"), chunk("other", "C2", page=3), chunk("RW", "C3")
    ], "baseline")

    assert result["status"] == "absent"


def test_repeated_information():
    result = score_reference(example("Overview"), [
        chunk("Over", "C1"), chunk("view ", "C2"),
        chunk("Overview ", "C3"), chunk("Overview", "C4")
    ], "baseline")

    assert result["status"] == "intact"
    assert result["matching_chunk_ids"] == ["C3", "C4"]


def test_long_reference():
    text = "A" * 501
    result = score_reference(example(text), [
        chunk("A" * 500, "C1"), chunk("A", "C2")
    ], "baseline")

    assert result["status"] == "fragmented"
    assert result["eligible_single_chunk"] is False


def test_size_compliance():
    result = score_size([
        chunk("A" * 500, "C1"), chunk("B" * 501, "C2")
    ])

    assert result["total_chunks"] == 2
    assert result["compliant"] == 1
    assert result["oversized_count"] == 1
    assert result["max_chars"] == 501
    assert result["compliance_rate"] == 0.5
    assert result["oversized_chunks"][0]["id"] == "C2"


def test_denominators():
    result = summarize([
        {"status": "intact"},
        {"status": "fragmented"},
        {"status": "absent"}
    ])

    assert result["total"] == 3
    assert result["covered"] == 2
    assert result["coverage_rate"] == 2 / 3
    assert result["intact_rate"] == 1 / 3
    assert result["fragmentation_rate"] == 1 / 3
    assert summarize([])["coverage_rate"] is None


def test_gold_source_occurrences():
    count = validate_examples(
        [example("Overview")],
        {2: {"text": "Overview again Overview", "scanned": False}},
        "test.pdf"
    )

    assert count["G1"] == 2


def test_invalid_gold_rejected():
    try:
        validate_examples(
            [example("Overview")],
            {2: {"text": "Interface", "scanned": False}}, "test.pdf"
        )
    except ValueError:
        pass
    else:
        assert False, "Un gold invalid nu trebuie acceptat"

def test_partial_hex_reference():
    for method in ("baseline", "layout_aware"):
        result = score_reference(
            example("CTRL 0x1"),
            [chunk("CTRL 0x10")],
            method
        )

        assert result["status"] == "absent"

def test_partial_reference_at_boundary():
    result = score_reference(
        example("CTRL 0x1"),
        [
            chunk("CTRL 0x1", "C1"),
            chunk("0 RW", "C2")
        ],
        "baseline"
    )

    assert result["status"] == "absent"
