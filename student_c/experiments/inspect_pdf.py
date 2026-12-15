from pathlib import Path
import pymupdf

ROOT = Path(__file__).resolve().parents[1]
HANDOUTS = ROOT.parent / "shared" / "handouts"

pdf_path = HANDOUTS / "inputs" / "tmr_datasheet_rev0.9_draft.pdf"

with pymupdf.open(pdf_path) as document:

    print("Document:", pdf_path.name)
    print("Numar pagini:", len(document))

    for page_number, page in enumerate(document, start=1):

        text = page.get_text()
        blocks = page.get_text("blocks")
        images = page.get_images()

        print(f"\nPagina {page_number}")
        print("Caractere:", len(text.strip()))
        print("Blocuri:", len(blocks))
        print("Imagini:", len(images))
        print("Rotatie:", page.rotation)

        if not text.strip() and images:
            print("ATENTIE: posibila pagina scanata!")