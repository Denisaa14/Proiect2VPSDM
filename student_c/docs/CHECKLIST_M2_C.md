# Audit M2-09 – Student C (snapshot T02_M2_before_final_report.zip)

Surse: ProjectTopicsAutomation (2)(1).pdf, p.1–3 și Topic 2; Milestone 1 Submission Guidelines (1)(2).md, secțiunea Topic 2; Milestone 2 — Required Results (end of week 4)(3).pdf, pp.1–3,6. Pentru M2 primează cerința de rulare pe toate cele trei PDF-uri din pack, nu cele cinci menționate generic în descrierea inițială. Au fost inspectate fișierele efective din arhivă, nu un branch live. Etichetă: audit și documentație propuse cu ajutor AI, de verificat de Student C.

## 1. Checklist

| Cerință | Stare în arhiva primită | Dovezi / ce lipsește |
|---|---|---|
| Baseline și layout-aware pe trei PDF-uri | Îndeplinită | student_c/src/baseline.py:5–27, layout_chunker.py:7–87; results/chunking_scores.json, context_budget.json. |
| Scorer seed, document/pagină/text | Îndeplinită | src/scorer.py:15–95; results/m2_check_text_score.json; tests/test_scorer.py. |
| Comparație directă păstrare referințe | Îndeplinită pentru setul ales | src/chunking_scorer.py; gold/chunking_examples.json; results/chunking_scores.json. Rămâne validare vizuală. |
| Acuratețe celule, baseline vs improved | Parțial | src/table_scorer.py; results/table_scores.json; stud. B 54/116 vs 116/116, dar extractorul B este cel variat, nu chunkerul C. Necesită experiment controlat downstream cu C. |
| Acuratețe citări baseline/layout-aware | Parțial | src/citation_scorer.py și results/citation_scores.json: text găsit 35/35 vs 37/37, citări complete 0/35 vs 0/37 deoarece secțiunea lipsește. Citările native A/B sunt măsurate distinct. |
| Identitate fișier, pagină, secțiune validă (țintă generală 100%) | Parțial | shared/handouts/common/schema/source.schema.json; A saved 62/72 citări complete; C nu emite section; B intervale secțiuni și Appendix A problematice. Consistența ID din seed nu este validare de apartenență. |
| Tabele split și rotite, date livrate | Parțial / revizie A+B | student_a/out/{tmr,gpio,skb}/sections.json, chunks.jsonl; student_b/out/{tmr,gpio,skb}/tables.json și tables.baseline.json; layout separat pe studenți, nu în out/ comun; section_links_b.json = M1_snapshot pentru TMR/GPIO, not_available pentru SKB. TMR gold multi-page 50/50, GPIO rotit 63/63 improved; nu certifică toate tabelele. |
| Dimensiune per chunk față de bugetul modelului la 8 GB | Parțial | shared/docs/M1.md:47,164–170 fără buget numeric predefinit; src/context_budget.py:12–39; rapoartele 1024 și 512 reale/regenerate. UTF-8 bytes proxy, fără tokenizer/model, RAM measured=false. |
| Limita 500 caractere | Îndeplinită pe inputuri reale C, nu universal | layout_chunker.py:39–46 break_long_words=False; context_budget.json synthetic_experiment: încălcări 600/1100. A 3 chunk-uri de 555 = reper comparativ, nu contract A. |
| Gold de evaluare cu etichetare manuală | Parțial | seed comun; student_b/member_b/gold/examples.json; student_a/member_a/gold/; student_c/gold/chunking_examples.json selectat cu AI și verificat automat, nu integral manual. Jurnalul C notează control TMR 50/50 și exemple GPIO/SKB. Verificarea manuală a fiecărei poziții GPIO/SKB nu e documentată granular. |
| M1 headers/footers excluse | Parțial | student_a/member_a/chunker.py:184, section_tree.py:83–99. C baseline/layout nu filtrează. Echipa trebuie să probeze că artefactele integrate nu le includ. |
| M1 scan tratat, nu doar flag | Parțial pe integrare; A/B au transcrieri | student_a/member_a/data/transcriptions/tmr_page_5.json; student_a/member_a/extract.py:44–135; student_b/member_b/manual_scan.json. C flag p.5 și citare neverificată; nu OCR/validare independentă. |
| M1 căi și placeholder-e | Parțial | student_c/results/m2_before_paths.txt, m2_after_paths.txt; shared/docs/M1.md:120,123–124,156–158,168–169 încă vechi. |
| CSV comparativ script-generated | Neîndeplinit în arhivă, propus și executat acum | student_c/src/eval_compare.py, student_c/results/eval_m2.csv (410 rânduri), 6 rapoarte; B CSV separat existent. Trebuie integrat în results/eval_m2.csv final comun de echipă. |
| Fault tests (tests/test_faults*) | Parțial în arhivă; organizare propusă și executată în copie | 90 funcții de test, log m2_context_tests.txt; majoritatea cazurilor negative există, numele inițiale nu urmează convenția. 8 noi teste strict pentru lipsuri relevante; local pytest încă de confirmat. |
| Decizii noi, min. două/membru | Neîndeplinit pentru C în arhivă | shared/DECISIONS.md conține D-C01/C02 M1, fără decizii C M2. Propuneri D-C03–C07 separat, aprobarea C restantă. |
| docs/M2.md cu membri, task split și M1 points fixed | Neîndeplinit în arhivă | shared/docs/M1.md există, M2.md lipsește. Draft M2_Student_C.md; A/B își completează secțiunile. Verificarea feedbackului individual de M1 (neatașat) rămâne necesară. |
| Draft innovation note maximum o pagină | Neîndeplinit în arhivă | propunere innovation_note_student_c.md; echipa decide nota finală comună, verifică încadrarea la export. |
| AI-log verbatim, dată, tool/version, verificare și decizie | Parțial | student_c/ai-log/student_c.md:9–11,73–75,168–215,216–710. Vezi §4. |
| run_all offline (fresh unzip, fără download) | Neîndeplinit comun | nu există README sau run_all în rădăcină; shared/run_member_b_and_checks.bat are pip install și căi vechi, nu regenerează A. Propus runner C local fără rețea, dependent de A/B regenerate. |
| requirements exact, instalare offline | Parțial | requirements.txt enumeră versiuni fixate, inclusiv pymupdf==2.2 și pytest==9.2.0; B environment raportează Python 3.12.0, PyMuPDF 1.26.7, pytest 9.0.2. Versiunile trebuie armonizate și disponibilitatea offline confirmată; wheels/ lipsește. Nu se introduc dependențe C noi. |
| Arhivă finală, size și structură | Parțial | arhiva primită 436337 bytes, fără .venv, modele sau binare build. Lipsesc README, run_all comun, docs/M2.md și structura comună finală. Numele de predare M2_T02_<team>.zip, o arhivă unică. |
| Demo și întrebare M1 | Neverificată | Documentul de feedback individual nu este disponibil. Pregătiți demonstrația live și întrebarea fiecărui membru. |

Docling a fost menționat ca posibilitate în M1, nu implementat/benchmarkat. Nu este impus ca bibliotecă în cerința M2, dar orice promisiune de benchmark din plan trebuie explicit corectată sau realizată, nu declarată îndeplinită. Nici CPU runtime/peak RAM și nici păstrarea structurată a formulelor/celulelor ca efect al chunkerului C nu sunt măsurate de rapoartele actuale.

## 2. Schema CSV și surse

| Raport exact | Structură citită | Scope / componentă |
|---|---|---|
| m2_check_text_score.json | file, baseline/layout_aware.{total_checks,passed_checks,match_rate}, structured | seed (C), secțiuni și consistență A, tabel B, legături A+B |
| table_scores.json | results[]: file, table_id, method, gold_cells, alignment, score | gold_tables / B, nu C |
| citation_scores.json | results[].groups[] cu component, method, source_text_accuracy, citation_accuracy și counts | emitted_units / C, A, B |
| chunking_scores.json | results[].methods[] cu all_references, eligible_single_chunk, overlength_references, size | referințe / C |
| context_budget.json | budget.evidence_tokens, results[].groups[].summary/details, synthetic_experiment | context_1024 / C și A |
| context_budget_512.json | aceeași structură, altă config | context_512 / C și A |

Cheie unică: document + component + method + scope + metric. Coloane: document, component, method, scope, metric, numerator, denominator, value, unit, status, limit, source_file. Frațiile sunt în [0,1] (nu procente); înmulțire cu 100 doar la afișare. Media are sumă/măsurători, maximele și numerele absolute au numărător/numitor goale. Necunoscut = celulă goală, nu 0. Status estimated pentru metricile de tokeni estimați. Pentru tabele ambigue, păstrez numitorul gold și valoare necunoscută, fără eliminare. Status no_data pentru numitor zero. Scope include parametrul de context; caracterele sunt exportate o singură dată din raportul implicit, pentru a evita dublarea experimentului. Rânduri synthetic_word_* se exclud din totalurile pe PDF-uri. Nicio agregare a textului cu citările complete ori a C cu A/B. Sursa este raportul JSON exact relativ la rădăcina repository-ului. Lipsa unui raport ori set incomplet de grupuri produce eroare, nu scor fals. Limitare: nu validează exhaustiv orice structură JSON arbitrară și nu detectează toate rapoartele vechi; folosiți runnerul, care le regenerează din același snapshot.

## 3. Fault injection – organizare fără duplicare

Redenumire propusă în student_c/tests/, păstrând toate funcțiile și aserțiunile:

| Fișier original | Nume nou | Teste | Exemple de cazuri defecte (nume de funcții) |
|---|---|---:|---|
| test_scorer.py | test_faults_scorer.py | 14 | test_wrong_page, test_wrong_file, test_same_text_different_files, test_empty_expected_text, test_missing_metadata (inclusiv page), test_split_text, test_score_records_missing, test_score_structured_references |
| test_table_scorer.py | test_faults_table_scorer.py | 12 | test_incorrect_cells, test_missing_cells (missing cell), test_extra_cells, test_empty_cells, test_wrong_document, test_missing_table, test_ambiguous_start, test_ambiguous_continuation, test_missing_continuation; test_split_table control pozitiv |
| test_citation_scorer.py | test_faults_citation_scorer.py | 22 | test_wrong_document/page, test_nonexistent_quote, test_wrong_section_same_page/range, test_metadata_mismatch, test_empty_source, test_whitespace_quote, test_manual_transcription, test_scanned_page, test_chunk_without_section, test_ambiguous_quote, test_missing_section_index, test_inherited_cells, test_changed_row_value, test_rotated_page, test_partial_hex_value, test_partial_token_start, test_partial_chunk_proxy |
| test_chunking_scorer.py | test_faults_chunking_scorer.py | 22 | test_absent, test_partially_present_not_fragmented, test_wrong_document/page, test_no_cross_page_join, test_no_cross_document_join, test_no_skipping_chunks, test_no_join_across_other_page, test_layout_not_join_inside_word, test_long_reference, test_size_compliance, test_invalid_gold_rejected, test_partial_hex_reference, test_partial_reference_at_boundary |
| test_context_budget.py | test_faults_context_budget.py | 16 | test_invalid_configurations, test_over_character_limit_but_context_fits, test_over_context_limit, test_unicode_byte_estimate, test_empty_and_whitespace_chunks, test_missing_or_non_string_text, test_invalid_estimator_input, test_summary_denominators_and_violations, test_empty_group |
| test_student_c.py | neschimbat | 4 | teste de control pentru baseline, TMR layout, determinism |

Total original 90; nu copiem fișierele vechi lângă cele redenumite. Testele pozitive rămân lângă controalele negative. Noi: test_faults_citation_metadata.py (1 funcție injectează lipsă page nativ, conflict page obiect/source, line nenul pentru PDF); test_faults_eval_compare.py (7 funcții: raport rată inconsistentă, raport lipsă, gold duplicat, aliniere ambiguă, context 512 suprascris cu implicit, grup citări lipsă, determinism CSV și separare componente). Total propus 98. Nu înseamnă că toate combinațiile posibile ale JSON-urilor sunt acoperite (de ex. scorer structural vechi accesează direct câmpuri obligatorii și nu gestionează arbitrar obiecte malformate; nu este modificat aici). Pentru fiecare check comun A/B, membrii responsabili trebuie să își asigure fault tests proprii. 

## 4. Audit jurnal AI

- Intrări M1 AI-01/02 conțin dată, instrument, versiunea declarată, prompt, utilizare și verificare. AI-03–06 au prompturi, dar nu câmpurile de dată, model, verificare/decizie pentru fiecare; textul spune explicit că unele intrări sintetizează interacțiuni, ceea ce NU îndeplinește integral obligația verbatim.
- În M2, după AI-06 urmează Prompt 02; nu am găsit intrarea M2-01 separată cu analiza arhitecturii. Prompt 03 și M2-04–08 sunt prezente în corpul jurnalului; 02 are dată, dar multe intrări nu au dată/instrument/versiune pentru fiecare prompt. Nu se deduce retrospectiv versiunea reală din modelul curent.
- M2-05 documentează controlul gold, dar nu o fișă celulă-cu-celulă GPIO/SKB; M2-06 notează STATUS, secțiune 4 și corectarea hex; M2-07 declară clar că gold nu este vizual validat integral; M2-08 declară estimatorul și lipsa benchmarkului RAM. Aceste limitări trebuie păstrate.
- Compară jurnalul cu istoricul real al conversațiilor și logurile de lucru. Adaugă integral mesajele lipsă și continuările de depanare, datele reale, numele/versiunea modelului afișate atunci (sau „versiune exactă necunoscută” dacă imposibil de recuperat), codul folosit, ce ai respins și dovada verificării tale. Nu reconstrui prompturi din memorie ca și cum ar fi verbatim.
- Adaugă draftul AI_log_M2_09.md în jurnal numai după verificare, completând rezultatul testelor locale și deciziile personale. Codul și documentele noi sunt AI-assisted; gold chunking propus cu AI, verificat automat și doar parțial vizual. Nu îl eticheta by hand.

## 5. Reproducere efectiv verificată

Mediul asistentului: Python 3.12.16, PyMuPDF 1.26.6, pytest indisponibil. Nu s-au instalat pachete sau accesat servicii online. Am folosit aceleași fișiere și funcții de test cu tmp_path temporar unde era necesar, direct prin runpy; 98/98 funcții au trecut, nu pretindem o sesiune pytest. Rezultatul local anterior al utilizatoarei este 90/90, m2_context_tests.txt. 

Rulat de două ori `python run_student_c.py`; rapoartele JSON M2 și CSV au avut hash-uri identice între rulări în acest mediu; trei fișiere M1 verificate (score_seed.json, baseline.txt, layout_chunks.json) neschimbate; restul directorului results istoric nu este destinație a runnerului. Am comparat CSV-ul din rezultatele arhivei cu CSV-ul din reconstrucție: identic. Experimentul 512 a fost regenerat, 141/144; implicit 144/144. 

Raportul original indică pymupdf_version 2.2 față de 1.26.6 aici. Diferențe de SHA-256 pentru GPIO, SKB și gold, demonstrabil din conversii de linii: după înlocuirea CRLF cu LF pentru bytes, obțin EXACT hash-ul din snapshot:
- GPIO original raport c7ba0e6ee11de7b6c36528908625db17b0e69e2a660ff545ce5443833528339a; arhivă 6018d747c79347888f7d3c38727876d6e3e7504bf4cb511749467fd0a4d6afd3.
- SKB raport 0584c7969e0c3865f7db4acfe20528ee5afef6147a918d3ac7e17d0653dc2b12; arhivă 60dfb8de8a8f69f219a293360446549948bb15e07d8baf35cac23d33fa5baa46.
- gold raport 05be721d5cac4f8940dba4f108c7a5b9e21972714e075d849a3c1047607ef0c2; arhivă 10ff1c3cc7ffdeab410ef9f864aa1d72c5404391d1159cb68e972c320ddcf2d4.

TMR hash identic. Nu s-a modificat niciun PDF/gold. Egalitatea normalizării indică transformare newline, nu demonstrează cine a făcut-o. Propunere comună de .gitattributes (doar după coordonare): `*.pdf -text`; alegeți politica `*.json text eol=lf` numai după evaluare și nu rescrieți documente source. Folosiți PDF-urile originale primite și regenerați rapoartele după stabilire. Nu folosiți normalizarea de linii ca substitut pentru hash-ul brut al PDF-urilor. 
