# Integrare M2-09 — patch Student C (AI-assisted)

Acest pachet conține numai fișiere noi propuse; nu este arhiva finală a echipei. Nu suprascrie arhiva inițială, nu înlocuiește întregul student_c. 

## Fișiere

Copiază din pachet în exact aceleași destinații din repo:
- student_c/src/eval_compare.py
- student_c/run_student_c.py
- student_c/tests/test_faults_eval_compare.py
- student_c/tests/test_faults_citation_metadata.py
- student_c/results/eval_m2.csv (generat efectiv; poate fi regenerat)
- student_c/results/m2_final_verification.txt (dovadă execuție asistent, nu log pytest personal).

În proposals/ sunt drafturi pentru coordonarea cu echipa:
- M2_Student_C.md → contribuția C în shared/docs/M2.md; lista membrilor începe raportul.
- DECISIONS_Student_C.md → adaugă rândurile D-C03–C07 la shared/DECISIONS.md după verificare.
- innovation_note_student_c.md → draft comun de max. o pagină, locație de stabilit (de ex. shared/docs/innovation_note.md).
- CHECKLIST_M2_C.md → checklist de lucru, nu document oficial al echipei.
- AI_log_M2_09.md → append în student_c/ai-log/student_c.md după ce completezi verificările tale.

## Redenumește, nu duplica
Din rădăcina repository-ului, PowerShell:
```powershell
git mv student_c/tests/test_scorer.py student_c/tests/test_faults_scorer.py
git mv student_c/tests/test_table_scorer.py student_c/tests/test_faults_table_scorer.py
git mv student_c/tests/test_citation_scorer.py student_c/tests/test_faults_citation_scorer.py
git mv student_c/tests/test_chunking_scorer.py student_c/tests/test_faults_chunking_scorer.py
git mv student_c/tests/test_context_budget.py student_c/tests/test_faults_context_budget.py
```
Nu schimba test_student_c.py și nu copia din nou testele vechi. Dacă echipa are comenzi hardcodate către vechile nume, actualizați acele referințe (inclusiv documentația curentă; nu modificați logurile istorice).

## Rulare, din student_c/
Mediul virtual existent activat, dependențe deja instalate; fără pip install în runner. Înainte de C, echipa regenerează A și B și confirmă că sunt versiuni din același commit:
- shared/handouts/inputs/*.pdf și seed/tmr_pages_1_2.gold.json.
- student_a/results/student_a_{tmr,gpio,skb}.json, incluzând transcrierea marcată.
- student_b/out/{tmr,gpio,skb}/tables.baseline.json și tables.json, plus student_b/member_b/gold/examples.json.
- student_b/results/student_b_tmr.json (compatibil scorerului seed, verificat față de output actual).
- student_c/gold/chunking_examples.json.

```powershell
cd student_c
$before = (Get-FileHash results/score_seed.json).Hash
python run_student_c.py --with-tests
# Dacă scriptul a eșuat, oprește verificarea; nu publica rezultate vechi.
$after = (Get-FileHash results/score_seed.json).Hash
$before -eq $after
python -m pytest tests -k test_faults -v
python -m pytest tests -v
python -m src.eval_compare
$first = (Get-FileHash results/eval_m2.csv).Hash
$alt = (Get-FileHash results/context_budget_512.json).Hash
python run_student_c.py
$first -eq (Get-FileHash results/eval_m2.csv).Hash
$alt -eq (Get-FileHash results/context_budget_512.json).Hash
Import-Csv results/eval_m2.csv | Where-Object { $_.metric -eq "intact_rate" -and $_.scope -eq "eligible_single_chunk" } | Format-Table document, method, numerator, denominator, value
```
Pentru selecția fault tests pe toate platformele: `python -m pytest tests -k test_faults -v`; nu este necesar globul PowerShell. Așteptare dacă nu există diferențe de mediu: 98 teste, 410 rânduri de metrici. Verifică rezultatele efective, nu presupune succes.

Scriptul rulează modulele în ordinea scorer, table_scorer, citation_scorer, chunking_scorer, context restrictiv (1024 - 256 - 256 = 512), redenumește fișierul restrictiv în staging, context implicit, eval_compare, opțional pytest. Nu rulează B/A, nu instalează nimic; scrie numai rapoartele M2 după succes. Dacă se rulează doar eval_compare, acesta citește rapoartele deja existente, nu le regenerează. Dacă se rulează direct src.scorer se suprascrie numele M1 score_seed.json; nu folosi acea comandă în repo pentru regenerarea M2. 

## Coordonare înainte de predare

1. A și B să confirme regenerarea tuturor fișierelor curente, corecteze intervalele secțiunilor și linkurile B M1_snapshot; verificați manual scanul, tabelul rotit, anteturile/subsolurile și gold. Nicio modificare la colegi în patch.
2. Decideți integrarea efectivă A/B/C pentru comparația end-to-end asupra celulelor și citărilor complete; dacă nu este realizată, cereți confirmarea profesoarei și marcați limitarea. Nu etichetați scorurile B drept scorurile chunkerului C.
3. Armonizați versiunea PyMuPDF și restul requirements; verificați instalarea/rularea offline pe al doilea mediu, pachete disponibile local/wheels conform cerinței (nu includeți .venv). Protejați PDF-urile ca binare, verificați originalele și hash-urile brute.
4. Adăugați README, run_all comun care regenerează A apoi B folosind A actual, apoi C + testele întregii echipe. Stabiliți datele livrate out/<pdf>/sections.json, chunks.jsonl, tables.json și results/eval_m2.csv: copiere/integrare a fișierelor, fără duplicarea rândurilor și fără schimbarea semanticii metrice. Păstrați M1 istoric separat de rezultate curente.
5. Completați docs/M2.md, deciziile, nota de inovație, feedbackul M1 inclusiv placeholder-e; asigurați-vă că toate metricile citate provin din CSV/regenerări.
6. Finalizați AI log verbatim, marcarea AI-assisted, verificările manuale și întrebările individuale. Notați dacă bugetul rămâne estimat; pentru validare 8 GB alegeți model/tokenizer și benchmark real, conform regulilor privind modelul, fără a împacheta greutățile.
7. Testați fresh unzip offline, zip echipă M2_T02_<team>.zip <50 MB, fără cache, modele, binare, .venv. O singură arhivă identică predată conform regulilor.
