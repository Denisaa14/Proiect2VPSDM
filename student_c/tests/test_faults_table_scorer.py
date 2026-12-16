
from src.table_scorer import compare_cells, score_table


def make_gold(pages=None):
    return {
        "file": "tmr.pdf",
        "id": "T3-1",
        "section": "4",
        "pages": pages if pages is not None else [3],
        "header": ["Register", "Reset"],
        "rows": [["CTRL", "0x10"], ["LOAD", "0x20"]]
    }


def make_table(table_id, pages, rows, caption=None):
    return {
        "file": "tmr.pdf",
        "id": table_id,
        "section": "4",
        "pages": pages,
        "header": ["Register", "Reset"],
        "caption": caption,
        "rows": [{"cells": row} for row in rows]
    }


def make_document(tables):
    return {
        "file": "tmr.pdf",
        "tables": tables
    }


def test_correct_cells():
    result = compare_cells(
        [["A", "0x10"]],
        [["A", "0x10"]]
    )

    assert result["correct"] == result["total"] == 2
    assert result["accuracy"] == 1.0


def test_incorrect_cells():
    result = compare_cells(
        [["A", "0x10"]],
        [["A", "0X10"]]
    )

    assert result["correct"] == 1
    assert result["incorrect"] == 1
    assert result["accuracy"] == 0.5


def test_missing_cells():
    result = compare_cells(
        [["A", "0x10"], ["B", "0x20"]],
        [["A"]]
    )

    assert result["total"] == 4
    assert result["correct"] == 1
    assert result["missing"] == 3
    assert result["accuracy"] == 0.25


def test_extra_cells():
    result = compare_cells(
        [["A"]],
        [["A", "0x10"]]
    )

    assert result["total"] == 1
    assert result["extra"] == 1
    assert result["accuracy"] == 1.0


def test_empty_cells():
    assert compare_cells(
        [[""]], [[""]]
    )["correct"] == 1

    assert compare_cells(
        [[""]], [[None]]
    )["incorrect"] == 1

    assert compare_cells(
        [[""]], [[]]
    )["missing"] == 1


def test_wrong_document():
    gold = make_gold()

    document = {
        "file": "gpio.pdf",
        "tables": []
    }

    assert score_table(gold, document)["score"] is None

    table = make_table("T3-1", [3], gold["rows"])
    table["file"] = "gpio.pdf"

    result = score_table(gold, make_document([table]))

    assert result["alignment"]["status"] == "wrong_document"
    assert result["score"] is None


def test_split_table():
    gold = make_gold([3, 4])

    first = make_table(
        "T3-1", [3], [gold["rows"][0]], "Register map"
    )
    second = make_table(
        "T4-1", [4], [gold["rows"][1]]
    )

    result = score_table(
        gold, make_document([second, first])
    )

    assert result["alignment"]["fragment_ids"] == [
        "T3-1", "T4-1"
    ]

    assert result["alignment"]["covered_pages"] == [3, 4]
    assert result["score"]["correct"] == 4


def test_missing_table():
    result = score_table(make_gold(), make_document([]))

    assert result["alignment"]["status"] == "missing_table"
    assert result["score"]["missing"] == 4
    assert result["score"]["accuracy"] == 0.0

def test_ambiguous_start():
    gold = make_gold()

    first = make_table("T3-1", [3], gold["rows"])
    second = make_table("T3-2", [3], gold["rows"])

    result = score_table(
        gold, make_document([first, second])
    )

    assert result["alignment"]["status"] == "ambiguous_start"
    assert result["score"] is None


def test_ambiguous_continuation():
    gold = make_gold([3, 4])

    first = make_table(
        "T3-1", [3], [gold["rows"][0]], "Register map"
    )
    second = make_table(
        "T4-1", [4], [gold["rows"][1]]
    )
    third = make_table(
        "T4-2", [4], [gold["rows"][1]]
    )

    result = score_table(
        gold, make_document([first, second, third])
    )

    assert result["alignment"]["status"] == "ambiguous_continuation"
    assert result["score"] is None


def test_missing_continuation():
    gold = make_gold([3, 4])

    first = make_table(
        "T3-1", [3], [gold["rows"][0]], "Register map"
    )

    result = score_table(
        gold, make_document([first])
    )

    assert result["alignment"]["status"] == "partial"
    assert result["score"]["missing"] == 2
    assert result["score"]["accuracy"] == 0.5

    first["pages"] = [3, 5]

    result = score_table(
        gold, make_document([first])
    )

    assert result["alignment"]["status"] == "unresolved_order"
    assert result["score"] is None


def test_id_fallback():
    gold = make_gold()

    table = make_table("T3-1", [3], gold["rows"])
    table["header"] = ["Wrong", "Header"]

    result = score_table(
        gold, make_document([table])
    )

    assert result["alignment"]["match_rule"] == "id_page"
    assert result["score"]["accuracy"] == 1.0
