from pathlib import Path
import pymupdf


def extract_plain_chunks(pdf_path, chunk_size=500):

    chunks = []

    with pymupdf.open(pdf_path) as document:

        for page_number, page in enumerate(document, start=1):

            text = page.get_text().strip()

            for start in range(0, len(text), chunk_size):

                chunk = text[start:start + chunk_size]

                chunks.append({
                    "id": f"C{len(chunks) + 1:03d}",
                    "file": pdf_path.name,
                    "page": page_number,
                    "text": chunk
                })

    return chunks


if __name__ == "__main__":

    ROOT = Path(__file__).resolve().parents[1]
    HANDOUTS = ROOT.parent / "shared" / "handouts"

    pdf_path = HANDOUTS / "inputs" / "tmr_datasheet_rev0.9_draft.pdf"

    chunks = extract_plain_chunks(pdf_path)

    print("Numar total de chunk-uri:", len(chunks))

    for chunk in chunks:
        print("\n", chunk)