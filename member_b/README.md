# Student B — PDF Whisperer / M1

From the original project root, on Windows (PowerShell):

```powershell
py -m venv .venv
.venv\Scripts\python.exe -m pip install -r member_b/requirements.txt
.venv\Scripts\python.exe member_b/table_extractor.py
.venv\Scripts\python.exe member_b/table_extractor.py --baseline
.venv\Scripts\python.exe -m pytest -q member_b/tests
.venv\Scripts\python.exe member_b/evaluate.py
```

Linux/macOS: use `python3 -m venv .venv` and `.venv/bin/python` instead.

## Innovation plan
Baseline: pdfplumber per-page ruled-table extraction, no rotation, continuation or manual scan recovery. Improved method: use column headers, x coordinates, page-boundary position, adjacent pages and absence of a new heading/caption to merge continuations. Normalize dominant sideways text with PyMuPDF in memory. Carry vertically merged cells forward while retaining original nulls. Each row has a source matching the supplied source schema. Output uses a separate ingestion-table schema because register_row.schema.json describes downstream semantic registers, not raw tables. Section IDs are provisional until integrated with Student A.

Metrics: >=95% logical-table cell agreement on independent gold (including headers; positional comparison penalizes extra/missing cells); 100% structurally valid row source references; successful multi-page merge. Three reference examples transcribed from the supplied PDFs, not generated from extractor output, are in gold/examples.json. Student must independently review/label them before submission. The scan is manually transcribed with provenance, not OCR; --no-manual disables the transcription. Special-case annotations are curated for the supplied documents, not automatically inferred for new PDFs. The four conflicts/qualifications are unresolved. Do not treat proposed revision changes as current requirements.

Results: output/ contains JSON for all three supplied PDFs and baseline, plus test/evaluation results. Gold covers only three selected tables, not all cells or the scanned page. The baseline score penalizes wrong table structure, not merely wrong character recognition. Source tests check file/page/section consistency and source schema, not every quote against the page text; scanned quotes require visual verification. The supplied validator is for downstream JSONL; it is not appropriate for raw tables. Two additional PDFs are needed if the original five-PDF course requirement applies.

## 5-minute team demo (B segment)
Run extraction, show TMR T3-1 pages 3 and 4, show GPIO Appendix A inherited cells and original nulls, show TMR scanned page flag and unresolved reset conflict, run tests and evaluation. Explain why identical headers alone are not sufficient. Show the decision log and independently verify one row from the original PDF.
