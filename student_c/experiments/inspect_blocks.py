from pathlib import Path
import pymupdf

ROOT = Path(__file__).resolve().parents[1]
ROOT = Path(__file__).resolve().parents[1]
HANDOUTS = ROOT.parent / "shared" / "handouts"

pdf_path = HANDOUTS / "inputs" / "tmr_datasheet_rev0.9_draft.pdf"

with pymupdf.open(pdf_path) as document:

    page = document[1]

    blocks = page.get_text("blocks")

    for index, block in enumerate(blocks, start=1):

        print(f"\n--- Blocul {index} ---")

        print("Coordonate:", block[:4])
        print("Text:", block[4])
        print("Tip:", block[6])