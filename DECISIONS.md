# Decision log

Fill in one row for every question, conflict or assumption you resolve. A row without evidence does not count.
Evidence = file + line/page you read, or the command you ran and the result file it wrote.

| ID | Question / conflict | Sources checked (file:line or page) | What I ran (command -> result file) | Decision | Why the other option is wrong | Confidence | Who |
| --- | --- | --- | --- | --- | --- | --- | --- |
| D-01 | | | | | | high / medium / low | |
| D-C01 | Fragmentarea textului la dimensiune fixă sau pe baza blocurilor | TMR datasheet, p. 3; src/baseline.py; src/layout_chunker.py | `python src/baseline.py` – results/baseline.txt; `python src/layout_chunker.py` – results/layout_chunks.json | Păstrez fragmentarea fixă pentru baseline și utilizez blocurile de text pentru metoda îmbunătățită. | Fragmentarea fixă poate despărți identificatori hardware. De exemplu, PRESCALE este împărțit în baseline, dar este păstrat integral în chunk-ul C013 din metoda layout-aware. | High | Denisa Maria Popa |
| D-C02 | Tratarea paginilor scanate: ignorare, semnalare sau OCR | TMR datasheet, p. 5; experiments/inspect_pdf.py; src/layout_chunker.py | `python experiments/inspect_pdf.py` – results/inspect_pdf.txt; `python src/layout_chunker.py` – results/layout_chunks.json; `python -m pytest tests/test_student_c.py -v` – results/student_c_tests.txt | Semnalez paginile fără text extractibil care conțin imagini, fără a implementa momentan OCR. | Ignorarea paginii ar ascunde existența informațiilor neextrase. OCR ar introduce complexitate suplimentară, fără să fie obligatoriu pentru partea mea în M1. | High | Denisa Maria Popa |