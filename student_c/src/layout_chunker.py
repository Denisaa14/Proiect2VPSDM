from pathlib import Path
import pymupdf
import textwrap
import json


def extract_layout_chunks(pdf_path, chunk_size=500):

    chunks = []
    scanned_pages = []

    with pymupdf.open(pdf_path) as document:

        for page_number, page in enumerate(document, start=1):

            text = page.get_text()
            blocks = page.get_text("blocks")
            images = page.get_images()

            # Detectarea posibilelor pagini scanate
            if not text.strip() and images:
                scanned_pages.append(page_number)
                continue

            current_text = ""
            current_boxes = []

            for block in blocks:

                # Pastram doar blocurile de text
                if block[6] != 0:
                    continue

                block_text = block[4].strip()
                bbox = block[:4]

                if not block_text:
                    continue

                # Impartim doar blocurile care depasesc limita
                if len(block_text) > chunk_size:
                    parts = textwrap.wrap(
                        block_text,
                        width=chunk_size,
                        break_long_words=False,
                        break_on_hyphens=False
                    )
                else:
                    parts = [block_text]

                for part in parts:

                    combined_text = (
                        current_text + "\n" + part
                        if current_text else part
                    )

                    # Salvam chunk-ul cand depaseste limita
                    if current_text and len(combined_text) > chunk_size:

                        chunks.append({
                            "id": f"C{len(chunks) + 1:03d}",
                            "file": pdf_path.name,
                            "page": page_number,
                            "text": current_text,
                            "bboxes": current_boxes
                        })

                        current_text = part
                        current_boxes = [bbox]

                    else:
                        current_text = combined_text
                        current_boxes.append(bbox)

            # Salvam ultimul chunk al paginii
            if current_text:

                chunks.append({
                    "id": f"C{len(chunks) + 1:03d}",
                    "file": pdf_path.name,
                    "page": page_number,
                    "text": current_text,
                    "bboxes": current_boxes
                })

    return chunks, scanned_pages


if __name__ == "__main__":

    ROOT = Path(__file__).resolve().parents[1]
    HANDOUTS = ROOT.parent / "shared" / "handouts"

    pdf_path = HANDOUTS / "inputs" / "tmr_datasheet_rev0.9_draft.pdf"

    chunks, scanned_pages = extract_layout_chunks(pdf_path)

    print("Numar total de chunk-uri:", len(chunks))
    print("Posibile pagini scanate:", scanned_pages)

    for chunk in chunks:
        print("\n", chunk)

    output_path = ROOT / "results" / "layout_chunks.json"

    output_path.parent.mkdir(parents=True, exist_ok=True)

    result = {
        "file": pdf_path.name,
        "method": "layout_aware_v1",
        "chunk_size": 500,
        "scanned_pages": scanned_pages,
        "chunks": chunks
    }

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(result, file, indent=4, ensure_ascii=False)

    print("\nRezultate salvate in:", output_path)