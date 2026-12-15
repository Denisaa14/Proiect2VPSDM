# Jurnal de utilizare AI – Student B

**Proiect:** T02 – The PDF Whisperer | **Etapa:** M1  
**Student:** Prahoveanu Daria 
**Instrument:** ChatGPT GPT-6.2

## AI-01 – Analiza cerințelor (30.11.2026)

**Solicitare:** Analizează documentația Topic 2 și identifică responsabilitățile și livrabilele Studentului B pentru M1.

**Utilizare și verificare:** Am folosit propunerea de extragere a tabelelor cu pdfplumber și export JSON cu referințe. Responsabilitățile au fost confruntate ulterior cu ghidul M1. Schema inițială a rămas provizorie.

## AI-02 – Adaptarea la documentele reale (02.12.2026)

**Solicitare:** Adaptează extractorul la pachetul profesorului, inclusiv tabele rotite, celule unite și continuări fără marcaj explicit.

**Utilizare și verificare:** Codul a fost adaptat pentru TMR, GPIO și SKB. Am rulat personal testele pe Windows: 8 teste trecute, un avertisment, 1,43 secunde. Am păstrat contradicțiile PRESCALE (0x3/0x7) și DEBOUNCE (0x10/0x20), fără alegere arbitrară. OCR automat a fost amânat; pagina scanată este transcrisă cu asistență AI. Deciziile propuse D-B01–D-B04 necesită asumare personală.

## Cum am verificat răspunsurile AI

Am verificat soluțiile propuse de AI prin rularea codului în Visual Studio Code și prin analizarea rezultatelor obținute.

- Am comparat soluțiile propuse cu cerințele profesorului pentru Topic 2, Member B.
- Am rulat testele automate folosind `pytest`, obținând 8 din 8 teste trecute în versiunea inițială.
- Am analizat structura fișierelor JSON generate și modul de reprezentare a tabelelor, anteturilor, rândurilor și referințelor către paginile originale.
- Am analizat mecanismul de îmbinare a tabelelor care continuă pe mai multe pagini.
- Am identificat limitările implementării, precum transcrierea manuală a paginii scanate și lipsa coordonatelor în fișierele JSON.
- Am discutat formatul datelor necesar pentru integrarea cu ceilalți membri ai echipei.

Versiunea actualizată a proiectului a trecut 10 din 10 teste în mediul de execuție al asistentului AI. Verificarea locală a acestei versiuni și compararea manuală a exemplelor gold cu PDF-urile originale rămân necesare.

Nu am considerat răspunsurile AI automat corecte, ci am urmărit verificarea lor prin teste și prin raportarea la cerințele proiectului.

Am folosit urmatoarele comenzi:
py -m venv .venv
.venv\Scripts\python.exe -m pip install -r member_b/requirements.txt
.venv\Scripts\python.exe member_b/table_extractor.py
.venv\Scripts\python.exe -m pytest -q member_b/tests
.venv\Scripts\python.exe member_b/evaluate.py

## Concluzie

Utilizarea AI m-a ajutat să înțeleg cerințele proiectului, să dezvolt algoritmul de extragere și îmbinare a tabelelor și să identific problemele și limitările implementării. Soluțiile propuse au fost analizate și verificate prin teste automate și raportate la cerințele profesorului.

Pentru M1, am obținut o implementare funcțională, care permite extragerea structurată a tabelelor și integrarea rezultatelor cu modulele celorlalți membri. În etapa M2, voi urmări îmbunătățirea algoritmului, automatizarea procesării paginilor scanate și exportarea coordonatelor.

AI a fost utilizat ca instrument de sprijin pentru dezvoltare, testare și documentare, nu ca sursă de rezultate considerate automat corecte.

## M2 – 15.12.2026 – ChatGPT GPT-6.2 (current modification session)

### Actual user prompts (verbatim)

> I'm member B, please check what I'm supposed to do and tell me

Context: three screenshots of M2 instructions and `Proiect2VPSDM-main.zip`. The assistant reviewed the existing extractor, paths, gold examples and outputs. The earlier review reported failing tests due to mismatched paths. Historical model version for the review is not independently verified.

> Ok, can you modify them to work?

The assistant updated B only: corrected paths, restored the original source schema from the handout archive, added bounding-box export, semantic checks, fault tests, a per-document evaluator, shared-output generation, and B-specific scripts and documentation.

Verification by the assistant: `python student_b/member_b/run_member_b.py` → `logs/pytest_member_b.log`, `results/table_validation.json`, `results/eval_m2_b.csv`. The original 8 tests passed after path repair. Added tests check planted faults and original rotated-page geometry. The independent student verification of this M2 version is still pending.

Changes/rejections: did not report the M1 logical alignment score as cell accuracy; reconstruction is a separate metric. Did not generate invented coordinates for the scan or invent missing A section IDs. Did not label AI-assisted reference examples as hand-made. Member A/C source was left unchanged. Personal approval of the two new proposed decisions and additional manual gold verification are required.
