
from pathlib import Path
import pymupdf

from src.baseline import extract_plain_chunks
from src.layout_chunker import extract_layout_chunks


ROOT = Path(__file__).resolve().parents[1]
HANDOUTS = ROOT.parent / "shared" / "handouts"

PDF_PATH = HANDOUTS / "inputs" / "tmr_datasheet_rev0.9_draft.pdf"


# Test pentru fragmentarea la dimensiune fixa
def test_baseline_fixed_size(tmp_path):
    pdf_path = tmp_path / "test.pdf"

    with pymupdf.open() as document:
        page = document.new_page()
        page.insert_text((50, 50), "ABCDEFGHIJKLMNO")
        document.save(pdf_path)

    chunks = extract_plain_chunks(pdf_path, chunk_size=5)

    assert len(chunks) == 3

    assert [chunk["text"] for chunk in chunks] == [
        "ABCDE", "FGHIJ", "KLMNO"
    ]


# Test pentru pastrarea textului extras
def test_baseline_tmr():
    chunks = extract_plain_chunks(PDF_PATH)

    assert len(chunks) == 14

    with pymupdf.open(PDF_PATH) as document:
        for page_number, page in enumerate(document, start=1):

            page_chunks = [
                chunk["text"]
                for chunk in chunks
                if chunk["page"] == page_number
            ]

            assert "".join(page_chunks) == page.get_text().strip()

    for chunk in chunks:
        assert len(chunk["text"]) <= 500
        assert chunk["file"] == PDF_PATH.name


# Test pentru layout-aware si pagina scanata
def test_layout_tmr():
    chunks, scanned_pages = extract_layout_chunks(PDF_PATH)

    assert len(chunks) == 15
    assert scanned_pages == [5]

    with pymupdf.open(PDF_PATH) as document:
        for chunk in chunks:

            assert chunk["file"] == PDF_PATH.name
            assert 1 <= chunk["page"] <= len(document)
            assert chunk["page"] not in scanned_pages
            assert 0 < len(chunk["text"]) <= 500
            assert len(chunk["bboxes"]) > 0

            page = document[chunk["page"] - 1]

            valid_boxes = [
                tuple(block[:4])
                for block in page.get_text("blocks")
                if block[6] == 0
            ]

            for bbox in chunk["bboxes"]:
                assert tuple(bbox) in valid_boxes


# Test pentru reproductibilitate
def test_layout_deterministic():
    first_result = extract_layout_chunks(PDF_PATH)
    second_result = extract_layout_chunks(PDF_PATH)

    assert first_result == second_result
