# AI-Use Log — Member B (Topic 2: The PDF Whisperer)

- **Student:** Prahoveanu Daria (Member B)
- **Instrument:** ChatGPT (GPT-6.2 pentru redactarea curentă; etichetele exacte ale sesiunilor istorice nu sunt confirmate independent).
- **Etape:** Milestone 1 și Milestone 2
- **Scop:** Extragerea și reconstruirea tabelelor PDF, trasabilitatea datelor, validarea semantică, evaluarea și integrarea în proiectul comun.
- **Repository:** https://github.com/Denisaa14/Proiect2VPSDM

**Notă:** Solicitările tehnice de mai jos sunt reformulări retrospective ale interacțiunilor reale, nu citate literale. Anexa păstrează textele originale disponibile și descrierea mesajelor cu capturi. Rezultatele locale sunt diferențiate de rulările efectuate de asistent.

## Milestone 1

### Entry 1 — Analiza cerințelor și prototipul inițial

- **Data:** 30.11.2026
- **Solicitare:**
  > Analizează cerințele Topic 2 pentru Member B. Propune și implementează un prototip Python pentru extragerea tabelelor din PDF, reconstruirea continuărilor între pagini și exportul datelor în JSON, cu referințe la sursă și teste automate.
- **Ce am folosit și unde:** Prototipul `member_b_m1.zip`, bazat pe pdfplumber, schema JSON, evaluatorul și testele pentru un PDF sintetic.
- **Cum a fost verificat:** Asistentul a raportat 5/5 teste trecute pe PDF-ul sintetic. Responsabilitățile au fost confruntate ulterior cu ghidul M1.
- **Ce a fost modificat sau respins:** Prototipul sintetic a fost utilizat doar ca punct de plecare; rezultatele sale nu au fost prezentate drept măsurători pe documentele reale.

### Entry 2 — Adaptarea la pachetul profesorului

- **Data:** 02.12.2026
- **Solicitare:**
  > Adaptează extractorul existent la PDF-urile TMR, GPIO și SKB din pachetul profesorului. Tratează tabelele multipagină, tabelele rotite și celulele unite, fără a pierde informațiile despre proveniență.
- **Ce am folosit și unde:** `table_extractor.py`, `manual_scan.json`, `special_cases.json` și `tests/test_tables.py`, livrate în `T02_Student_B_M1.zip`.
- **Cum a fost verificat:** Asistentul a raportat 26 de tabele și 85 de rânduri extrase. Am rulat testele local în VS Code: 8/8 trecute, un avertisment, 1,43 secunde.
- **Ce a fost modificat sau respins:** Îmbinarea nu depinde exclusiv de marcajul „continued”. Valorile contradictorii PRESCALE (0x3/0x7) și DEBOUNCE (0x10/0x20) sunt păstrate. OCR automat a fost amânat; transcrierea asistată nu este prezentată drept OCR.

### Entry 3 — Formatul comun și integrarea cu colegii

- **Data:** 02.12.2026
- **Solicitare:**
  > Definește o interfață JSON pentru tabele, anteturi, rânduri, celule, pagini și coordonate, compatibilă cu secțiunile Studentului A și evaluatorul Studentului C. Pregătește documentația și fișierele necesare integrării.
- **Ce am folosit și unde:** `Format_comun_Student_B.md`, `Student_B_pentru_C.zip` și câmpurile `header`, `rows`, `cells`, `source`, `section` și `pages`.
- **Cum a fost verificat:** Structura a fost confruntată de asistent cu JSON-ul extras din TMR. Formatul comun a fost documentat; în M1 coordonatele erau doar o extensie propusă.
- **Ce a fost modificat sau respins:** Am păstrat pagina fizică numerotată de la 1 și referința individuală a fiecărui rând. Nu au fost introduse coordonate ilustrative în rezultatele efective.

### Entry 4 — Adaptarea la cerințele finale M1

- **Data:** 02.12.2026
- **Solicitare:**
  > Compară implementarea Studentului B cu Milestone 1 Submission Guidelines și completează livrabilele lipsă: rezultatele TMR, raportul cazurilor speciale, exemplele gold, scripturile de rulare, testele și documentația individuală.
- **Ce am folosit și unde:** `M1_T02_memberB.zip`, `out/tmr/tables.json`, `results/special_cases.csv`, `src/validate_gold.py`, `run_all.bat`, `run_all.sh` și `docs/M1.md`.
- **Cum a fost verificat:** Asistentul a raportat 10/10 teste trecute și 6/6 verificări ale metadatelor tabelului din seed. Rularea locală confirmată anterior este cea cu 8 teste.
- **Ce a fost modificat sau respins:** Scorul componentei B a fost separat de scorul comun. Exemplele gold suplimentare sunt asistate de AI și necesită verificare independentă; nu sunt declarate drept adnotări realizate exclusiv manual.

### Entry 5 — Documentația individuală și deciziile M1

- **Data:** 02–03.12.2026
- **Solicitare:**
  > Redactează contribuția individuală a Studentului B conform modelului profesorului, justifică deciziile tehnice cu surse și rezultate și organizează jurnalul AI astfel încât implementarea, testarea și limitările să fie prezentate clar.
- **Ce am folosit și unde:** Pagina individuală din `docs/M1.md`, deciziile D-B01 și D-B02 din `DECISIONS.md` și jurnalul Studentului B.
- **Cum a fost verificat:** Structura documentației a fost comparată cu cerințele M1; afirmațiile numerice provin din rezultatele raportate în proiect și din captura testelor locale.
- **Ce a fost modificat sau respins:** Am separat obiectivele M2 de rezultatele obținute în M1. Justificările deciziilor trebuie asumate personal, iar formulările retrospective nu înlocuiesc prompturile originale.

## Milestone 2

### Entry 6 — Analiza implementării existente și a cerințelor M2

- **Data:** 15.12.2026
- **Solicitare:**
  > Analizează repository-ul actual și cerințele M2 pentru Topic 2. Identifică funcționalitățile deja implementate de Studentul B, problemele de integrare și modificările necesare pentru o evaluare reproductibilă.
- **Materiale:** `Proiect2VPSDM-main.zip` și trei capturi cu cerințele M2.
- **Ce am folosit și unde:** Analiza extractorului, a testelor, a referințelor gold și a structurii de directoare din `student_b/` și `shared/handouts/`.
- **Cum a fost verificat:** Asistentul a raportat 8 teste eșuate din cauza căilor vechi după dezarhivare. Extragerea directă cu căile corecte a reprodus 26 de tabele și 85 de rânduri.
- **Ce a fost modificat sau respins:** A fost păstrat algoritmul existent, fără rescrierea componentelor A și C.

### Entry 7 — Coordonate, validare semantică și fault injection

- **Data:** 15.12.2026
- **Solicitare:**
  > Actualizează implementarea Studentului B pentru M2. Corectează căile relative, exportă coordonatele reale ale tabelelor, anteturilor, rândurilor și celulelor în sistemul original al paginii și adaugă validare semantică și teste cu erori introduse intenționat. Păstrează compatibilitatea cu modulele colegilor.
- **Ce am folosit și unde:** `student_b/member_b/table_extractor.py`, `table.schema.json`, `table_validator.py`, `tests/test_faults_b.py` și `run_member_b.py`.
- **Cum a fost verificat:** În arhiva `Proiect2VPSDM_M2_Member_B.zip`, `logs/pytest_member_b.log` consemnează 36/36 teste trecute în mediul asistentului. `results/table_validation.json` nu raportează erori pentru cele trei documente în acea rulare. Testele acoperă inclusiv geometria tabelelor rotite și referințe invalide.
- **Ce a fost modificat sau respins:** Coordonatele nemăsurate rămân `null`. JSON Schema este completată prin verificări semantice, nu înlocuită. Nu au fost inventate identificatoare de secțiuni lipsă. Deciziile propuse sunt D-B03 și D-B04.

### Entry 8 — Evaluarea celulelor și reconstruirea tabelelor

- **Data:** 15.12.2026 (parte a aceleiași solicitări de actualizare)
- **Solicitare:**
  > Extinde evaluarea astfel încât rezultatele să fie raportate separat pentru fiecare PDF și să diferențieze potrivirea celulelor de reconstruirea corectă a tabelelor multipagină. Documentează limitele setului gold și furnizează rezultatele evaluatorului comun.
- **Ce am folosit și unde:** `student_b/member_b/evaluate.py`, `gold/examples.json`, `results/eval_m2_b.csv` și fișierele baseline/improved.
- **Cum a fost verificat:** CSV-ul din arhiva M2 consemnează pentru improved: TMR 50/50, GPIO 63/63, SKB 3/3 celule potrivite, adică 116/116 celule din exemplele evaluate. TMR baseline are 50/50 celule, dar 0/1 reconstrucții logice corecte. Acestea sunt rezultate ale asistentului, limitate la setul disponibil.
- **Ce a fost modificat sau respins:** Nu am utilizat scorul de aliniere din M1 ca acuratețe universală. Evaluarea baseline GPIO din arhiva B folosește un numitor de 81, diferit de cele 63 de celule gold; pentru comparația finală trebuie utilizată metrica cu numitor fix a Studentului C (D-C03). Nu se afirmă că toate celulele celor trei PDF-uri au fost verificate.

### Entry 9 — Depanarea rulării locale și a schemei surselor

- **Data:** 15.12.2026
- **Solicitare:**
  > Analizează erorile din PowerShell și pytest. Identifică locația corectă a scriptului și a schemei JSON, verifică dacă fișierul disponibil este o schemă formală și propune o remediere care să nu elimine validarea surselor.
- **Ce am folosit și unde:** Calea `shared/handouts/common/schema/source.schema.json`, testul `test_sources` și fișierul original recuperat din arhiva M2.
- **Cum a fost verificat:** Capturile locale confirmă 35/36 teste trecute, cu un `FileNotFoundError` la schema surselor. La verificarea repository-ului din 16.12.2026, fișierul original era prezent la calea corectă. O nouă rulare locală cu 36/36 nu este confirmată în conversație.
- **Ce a fost modificat sau respins:** Nu am înlocuit schema formală cu `shared/tmr_datasheet_rev0.9_draft.schema.json`, care este un exemplu de structură. Nu am eliminat testul pentru a obține artificial un rezultat pozitiv.

### Entry 10 — Verificarea citării STATUS și a intervalului secțiunii 4

- **Data:** 16.12.2026
- **Solicitare:**
  > Investighează neconcordanța detectată de evaluatorul de citări pentru rândul STATUS din TMR. Compară rezultatele membrilor A și B și identifică dacă eroarea provine din extragerea tabelului sau din calcularea intervalului secțiunii.
- **Ce am folosit și unde:** `student_b/out/tmr/tables.json` (T3-1), `student_a/out/tmr/sections.json` (liniile 61–74) și `student_a/member_a/section_tree.py` (liniile 212–230).
- **Cum a fost verificat:** Asistentul a inspectat branch-ul `main`: T3-1 are `pages: [3,4]`, `section: "4"`, iar STATUS are `source.page: 4` și `source.section: "4"`. Studentul A declară `end_page: 3`; funcția `finalize_section_end_pages()` utilizează chunk-urile și subsecțiunile, fără să includă direct tabelele. Mesajul primit menționează și verificarea manuală a rândului STATUS în PDF.
- **Ce a fost modificat sau respins:** Referința corectă din B este păstrată. Corectarea intervalului secțiunii revine componentei A; nu se modifică artificial pagina rândului pentru a satisface evaluatorul. Decizia D-B05. Nu a fost efectuat un commit și nu a fost rerulat evaluatorul în această interacțiune.

### Entry 11 — Documentația finală și jurnalul AI M2

- **Data:** 15–16.12.2026
- **Solicitare:**
  > Actualizează jurnalul AI și deciziile Studentului B după modelul echipei. Documentează contribuția asistentului, fișierele afectate, dovezile testelor, limitările și soluțiile respinse, fără a confunda rezultatele locale cu cele din mediul AI.
- **Ce am folosit și unde:** Jurnalul M2, deciziile D-B03–D-B05 și prezentul document.
- **Cum a fost verificat:** Au fost consultate jurnalul M1, modelul Studentului A, fișierele de rezultate din arhiva M2 și verificarea GitHub descrisă anterior.
- **Ce a fost modificat sau respins:** Solicitările au fost reformulate pentru claritate academică, păstrând prompturile originale în anexă. Nu au fost atribuite studentului teste suplimentare neconfirmate.

## Verificarea răspunsurilor AI

Comenzi de rulare și reverificare din rădăcina repository-ului (PowerShell):

```powershell
.\.venv\Scripts\python.exe student_b/member_b/run_member_b.py
.\.venv\Scripts\python.exe -m pytest student_b/member_b/tests -v
Test-Path .\shared\handouts\common\schema\source.schema.json
```

Dovezi: `student_b/logs/pytest_member_b.log`, `student_b/results/table_validation.json`, `student_b/results/eval_m2_b.csv`, `student_b/out/tmr/tables.json` și capturile locale. În arhiva M2 inițială, unele rapoarte sunt la rădăcina `results/` și `logs/`; repository-ul comun consultat ulterior le conține sub `student_b/`.

## Concluzie

AI a contribuit la analiza cerințelor, implementare, depanare, testare și documentare. În M2, extractorul a fost extins cu coordonate, verificări semantice și evaluare pe celule, păstrând trasabilitatea informațiilor. Verificarea locală a evidențiat o problemă de cale a schemei, iar integrarea cu evaluatorul a identificat o neconcordanță în intervalul secțiunii 4. Rezultatele sunt raportate cu limitele lor: gold-ul necesită confirmare independentă, testarea locală finală trebuie reconfirmată, iar citările trebuie reevaluate după corectarea intervalului secțiunii.