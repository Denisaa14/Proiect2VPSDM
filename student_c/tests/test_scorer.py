from src.scorer import (
    normalize,
    check_text,
    score_chunks,
    score_records,
    score_structured
)
# Verificam normalizarea textului
def test_normalize():
    assert normalize("  Revision\n HISTORY  ") == "revision history"



# Verificam identificarea textului pe pagina corecta
def test_correct_page():
    chunks = [
        {"id": "C001", "file": "tmr.pdf",
         "page": 2, "text": "1 Overview"}
    ]

    result = check_text(chunks, "Overview", 2, "tmr.pdf")
    assert result["matched"] is True
    assert result["matching_chunks"] == ["C001"]


# Verificam respingerea unei pagini gresite
def test_wrong_page():
    chunks = [
        {"id": "C001", "file": "tmr.pdf",
         "page": 3, "text": "1 Overview"}
    ]

    result = check_text(chunks, "Overview", 2, "tmr.pdf")
    assert result["matched"] is False
    assert result["matching_chunks"] == []


# Verificam informatia impartita intre doua chunk-uri
def test_split_text():
    chunks = [
        {"id": "C001", "file": "tmr.pdf",
         "page": 2, "text": "Functional"},
        {"id": "C002", "file": "tmr.pdf",
         "page": 2, "text": "description"}
    ]

    result = check_text(
        chunks,
        "Functional description",
        2,
        "tmr.pdf"
    )

    assert result["matched"] is False


# Verificam calcularea scorului
def test_score_chunks():
    chunks = [
        {"id": "C001", "file": "tmr.pdf",
         "page": 2, "text": "1 Overview"}
    ]

    gold = {
        "file": "tmr.pdf",
        "sections": [
            {"id": "1", "title": "Overview", "page": 2},
            {"id": "2", "title": "Interface", "page": 2}
        ],
        "tables": []
    }

    result = score_chunks(chunks, gold)

    assert result["total_checks"] == 2
    assert result["passed_checks"] == 1
    assert result["failed_checks"] == 1
    assert result["match_rate"] == 0.5


# Verificam respingerea unui document gresit
def test_wrong_file():
    chunks = [
        {"id": "C001", "file": "gpio.pdf",
         "page": 2, "text": "1 Overview"}
    ]

    result = check_text(chunks, "Overview", 2, "tmr.pdf")

    assert result["matched"] is False
    assert result["matching_chunks"] == []


# Verificam selectarea documentului corect
def test_same_text_different_files():
    chunks = [
        {"id": "C001", "file": "gpio.pdf",
         "page": 2, "text": "1 Overview"},
        {"id": "C002", "file": "tmr.pdf",
         "page": 2, "text": "1 Overview"}
    ]

    result = check_text(chunks, "Overview", 2, "tmr.pdf")

    assert result["matched"] is True
    assert result["matching_chunks"] == ["C002"]

    result = check_text(chunks, "Overview", 2, "gpio.pdf")

    assert result["matched"] is True
    assert result["matching_chunks"] == ["C001"]


# Verificam respingerea textelor de referinta goale
def test_empty_expected_text():
    chunks = [
        {"id": "C001", "file": "tmr.pdf",
         "page": 2, "text": "1 Overview"}
    ]

    for expected_text in ["", "   ", "\t\n"]:
        result = check_text(
            chunks, expected_text, 2, "tmr.pdf"
        )

        assert result["matched"] is False
        assert result["matching_chunks"] == []


# Verificam respingerea chunk-urilor cu metadate lipsa
def test_missing_metadata():
    valid_chunk = {
        "id": "C001",
        "file": "tmr.pdf",
        "page": 2,
        "text": "1 Overview"
    }

    for field in ["id", "file", "page", "text"]:
        chunk = valid_chunk.copy()
        del chunk[field]

        result = check_text(
            [chunk], "Overview", 2, "tmr.pdf"
        )

        assert result["matched"] is False
        assert result["matching_chunks"] == []

        result = check_text(
            [chunk, valid_chunk], "Overview", 2, "tmr.pdf"
        )

        assert result["matched"] is True
        assert result["matching_chunks"] == ["C001"]


# Verificam documentul gold pentru toate tipurile de verificari
def test_score_chunks_document():
    gold = {
        "file": "tmr.pdf",
        "sections": [
            {"id": "1", "title": "Overview", "page": 2}
        ],
        "tables": [
            {
                "id": "T1",
                "caption": "Register map",
                "pages": [2],
                "header": ["Register", "Offset"]
            }
        ]
    }

    chunks = [
        {
            "id": "C001",
            "file": "gpio.pdf",
            "page": 2,
            "text": "Overview\nRegister map\nRegister Offset"
        }
    ]

    result = score_chunks(chunks, gold)

    assert result["total_checks"] == 3
    assert result["passed_checks"] == 0
    assert result["failed_checks"] == 3
    assert result["match_rate"] == 0.0

    # Repetam verificarea cu documentul corect
    chunks[0]["file"] = "tmr.pdf"

    result = score_chunks(chunks, gold)

    assert result["total_checks"] == 3
    assert result["passed_checks"] == 3
    assert result["failed_checks"] == 0
    assert result["match_rate"] == 1.0


# Verificarea unei sectiuni identificate corect
def test_score_records_correct():
    expected = [
        {"id": "1", "title": "Overview", "page": 2}
    ]

    actual = [
        {"id": "1", "title": "Overview", "page": 2}
    ]

    result = score_records(
        expected, actual, ["title", "page"]
    )

    assert result["passed_checks"] == 1
    assert result["match_rate"] == 1.0


# Verificarea unei sectiuni lipsa
def test_score_records_missing():
    expected = [
        {"id": "rev", "title": "Revision history", "page": 1}
    ]

    result = score_records(
        expected, [], ["title", "page"]
    )

    assert result["failed_checks"] == 1
    assert result["checks"][0]["id_found"] is False
    assert result["match_rate"] == 0.0


# Verificarea numarului de randuri dintr-un tabel
def test_score_records_rows():
    expected = [
        {"id": "T0-1", "rows": 2}
    ]

    actual = [
        {
            "id": "T0-1",
            "rows": [
                {"cells": ["A", "B"]},
                {"cells": ["C", "D"]}
            ]
        }
    ]

    result = score_records(
        expected, actual, ["rows"]
    )

    assert result["match_rate"] == 1.0

    # Eliminam un rand pentru a verifica detectarea erorii
    actual[0]["rows"].pop()

    result = score_records(
        expected, actual, ["rows"]
    )

    assert result["match_rate"] == 0.0


# Verificarea referintelor dintre componente
def test_score_structured_references():
    gold = {
        "file": "test.pdf",
        "sections": [],
        "tables": []
    }

    student_a = {
        "file": "test.pdf",
        "page_count": 2,
        "sections": [
            {
                "id": "1",
                "title": "Overview",
                "page": 1,
                "end_page": 2
            }
        ],
        "chunks": [
            {
                "chunk_id": "C001",
                "file": "test.pdf",
                "page": 1,
                "section": "1",
                "source": {
                    "file": "test.pdf",
                    "page": 1,
                    "section": "1"
                }
            },
            {
                "chunk_id": "C002",
                "file": "test.pdf",
                "page": 2,
                "section": "2",
                "source": {
                    "file": "test.pdf",
                    "page": 2,
                    "section": "2"
                }
            }
        ]
    }

    student_b = {
        "file": "test.pdf",
        "tables": [
            {"id": "T1", "section": "1"},
            {"id": "T2", "section": "2"}
        ]
    }

    result = score_structured(
        gold, student_a, student_b
    )

    references = result["chunk_reference_consistency"]

    assert references["total"] == 2
    assert references["valid"] == 1
    assert references["invalid_chunk_ids"] == ["C002"]

    assert result["unresolved_table_section_links"] == [
        {"table_id": "T2", "section": "2"}
    ]
