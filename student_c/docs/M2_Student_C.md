# T02 – The PDF Whisperer | Milestone 2
<!-- Draft AI-assisted; merge into shared/docs/M2.md with the other team members. -->

## Membri și repartizarea activităților M2

| Membru | Activitate M2 conform cerinței |
|---|---|
| Alecsandru Costa (A) | Arbore de secțiuni, chunk-uri cu pagină și secțiune, tratarea paginii scanate. |
| Prahoveanu Daria (B) | Extragere de tabele din TMR, GPIO și SKB, continuări multipagină și tabel rotit; evaluarea celulelor pe gold. |
| Denisa Maria Popa (C) | Baseline și layout-aware, evaluarea celulelor, citărilor și calității fragmentării, verificarea bugetului estimat de context, centralizarea rezultatelor și teste de fault injection. |

Acest text descrie contribuția C; membrii A și B își completează propriile secțiuni și confirmă rezultatele lor. Nu reprezintă raportul final al întregii echipe.

## M1 points fixed – Student C și integrare

- Reorganizarea repository-ului: scripturile C folosesc căi construite relativ la `student_c/` și `shared/handouts/`. Testele inițiale eșuate din cauza căilor sunt documentate în `student_c/results/m2_before_paths.txt` și remedierea în `m2_after_paths.txt` (același director). Rezultatele istorice M1 rămân separate.
- Evaluarea textuală verifică documentul, pagina, textul nevid și metadatele obligatorii; potrivirile din documente diferite sunt respinse. Seed-ul TMR rămâne 6/6 pentru ambele metode (CSV, scope seed).
- Arhiva analizată este sub limita de 50 MB și nu conține .venv sau modele. Dimensiunea arhivei finale a echipei trebuie reverificată înaintea predării.
- Pagina scanată TMR p.5 este semnalată de C. A și B includ transcrieri marcate în `student_a/member_a/data/transcriptions/tmr_page_5.json` și `student_b/member_b/manual_scan.json`; validatorul C nu le declară verificate automat. Nu s-a implementat OCR în C.
- Filtrarea anteturilor și subsolurilor există în fluxul A (`student_a/member_a/chunker.py`), nu în chunkerele C, care încă procesează textul brut. Punctul M1 este doar parțial remediat la nivelul proiectului; este necesară verificarea rezultatelor integrate.
- Scriptul local propus `student_c/run_student_c.py` regenerează rapoartele M2 pe baza PDF-urilor și rezultatelor A/B. Un `run_all` comun offline care regenerează și A/B și testele lor rămâne de coordonat. `shared/docs/M1.md` conține încă placeholder-e și căi vechi; corectarea comună rămâne necesară.

## Implementări M2 – Student C

| Modul din student_c/src | Responsabilitate |
|---|---|
| scorer.py | Acoperire textuală seed și consistență structurală, nu verificare semantică exhaustivă. |
| table_scorer.py | Acuratețea celulelor gold pe output-urile B; aliniere pe metadate, numitor fix, abateri separate. |
| citation_scorer.py | Existența citatului, document/pagină, metadate, secțiune și apartenență; categorii validated, incorrect, incomplete, unverified. |
| chunking_scorer.py | Acoperirea referințelor, păstrare integrală, fragmentare, absență, limite de caractere; același gold și aceleași PDF-uri. |
| context_budget.py | Verificare per chunk la 500 caractere și la bugete de context estimate; nu măsoară RAM. |
| eval_compare.py (propus M2-09) | Citește rapoartele JSON, validează numărătorii/numitorii și scrie CSV fără scoruri hardcodate. |

Baseline taie textul la intervale fixe de 500 de caractere, în interiorul fiecărei pagini. Algoritmul layout-aware păstrează blocuri de text și coordonate, grupează până la limită și fragmentează blocurile lungi la cuvinte; cuvintele indivizibile pot depăși limita. Algoritmii nu au fost rescriși în etapa de centralizare.

## Rezultate măsurate

Sursa valorilor din tabele: `student_c/results/eval_m2.csv`. Valoarea unui raport este numărător/numitor, nu media aritmetică a procentelor documentelor. Totalurile de mai jos se obțin prin însumarea numărătorilor și numitorilor rândurilor cu aceeași componentă, metodă, scope și metrică pentru cele trei PDF-uri; rândurile sintetice sunt excluse.

### Evaluarea efectului direct al fragmentării C

Scope `eligible_single_chunk`, metric `intact_rate`.

| PDF | Baseline | Layout-aware |
|---|---:|---:|
| TMR | 15/20 | 19/20 |
| GPIO | 16/20 | 19/20 |
| SKB | 7/10 | 10/10 |
| Total | 38/50 (76%) | 48/50 (96%) |

Diferență: +20 puncte procentuale. Din referințele eligibile, 12/50 sunt fragmentate în baseline și 2/50 în layout-aware; niciuna nu este absentă. Pentru întregul set (scope `all_references`), acoperirea este 53/53 în ambele metode; cele 3 referințe mai lungi decât limita sunt raportate separat (scope `overlength_references`), nu penalizate în metrica principală de păstrare într-un singur chunk. Reconstituirea se face doar din chunk-uri consecutive de pe același document și aceeași pagină, cu separatorul corespunzător metodei. Textul repetat pe o pagină este o singură referință. Pagina scanată TMR p.5 nu are gold textual independent în această evaluare. Exemplele suprapuse fac parte dintr-un set exploratoriu, nu observații statistice independente.

### Acuratețea celulelor – evaluarea output-urilor Studentului B

Scope `gold_tables`, metric `gold_cell_accuracy`.

| PDF | Baseline B | Improved B |
|---|---:|---:|
| TMR | 50/50 | 50/50 |
| GPIO | 1/63 | 63/63 |
| SKB | 3/3 | 3/3 |
| Total | 54/116 | 116/116 |

În GPIO baseline: 41 celule incorecte, 21 lipsă și 18 suplimentare. Numitorul este numărul pozițiilor gold; celulele suplimentare sunt raportate separat (`extra_cells`). Alinierea folosește metadatele, nu maximizarea potrivirilor; comparația exactă este pozițională. Un tabel ambiguu nu are scor numeric valid. Pragul general de 95% este atins de B improved pe acest gold, dar nu demonstrează performanța pe toate celulele și nu măsoară influența chunkerului C asupra extracției B.

### Citări

Scope `emitted_units`: fiecare unitate emisă rămâne în numitor, inclusiv citările incomplete, incorecte și neverificate. C și A folosesc chunk-uri, B rânduri de tabel. Câmpurile de secțiune nu sunt fabricate în C.

| PDF | C baseline text / complet | C layout-aware text / complet | A salvat text / complet | B baseline text / complet | B improved text / complet |
|---|---|---|---|---|---|
| TMR | 14/14 · 0/14 | 15/15 · 0/15 | 24/32 · 24/32 | 27/27 · 21/27 | 27/40 · 21/40 |
| GPIO | 15/15 · 0/15 | 15/15 · 0/15 | 31/31 · 30/31 | 25/31 · 21/31 | 34/34 · 21/34 |
| SKB | 6/6 · 0/6 | 7/7 · 0/7 | 9/9 · 8/9 | 11/11 · 11/11 | 11/11 · 11/11 |

Prima valoare folosește `source_text_accuracy` (document, pagină, existența textului și metadatele esențiale de proveniență), a doua `citation_accuracy` (suplimentar, secțiune și apartenență, consistența obiectului și eventuale valori de rând). 0 la citările complete ale C înseamnă citări incomplete (secțiunea lipsește), nu că textele sunt false. Proxy-ul textual provine din chunk, nu este o validare semantică independentă. Denumitorii B diferă fiindcă metodele emit un număr diferit de rânduri; nu reprezintă gold fix. Citarea completă nu dovedește acoperirea informației care nu a fost extrasă deloc.

Pentru seed-ul TMR, rezultatele structurale salvate sunt A secțiuni 4/4, B tabel 1/1, referințe interne A 32/32 și 0 legături tabel–secțiune nerezolvate după ID. Această verificare nu confirmă apartenența reală și nici intervalul tuturor rândurilor. În raportul de citări se păstrează neconcordanțele secțiunii 4 la continuările TMR și GPIO; Appendix A din GPIO lipsește din indexul A; citările manuale și ambigue necesită control uman.

### Dimensiunea chunk-urilor și bugetul estimat

| Document / metodă | Limită 500 caractere | Buget estimat 1024 | Buget estimat 512 |
|---|---:|---:|---:|
| TMR C baseline | 14/14 | 14/14 | 14/14 |
| TMR C layout-aware | 15/15 | 15/15 | 15/15 |
| TMR A saved | 31/32 | 32/32 | 31/32 |
| GPIO C baseline | 15/15 | 15/15 | 15/15 |
| GPIO C layout-aware | 15/15 | 15/15 | 15/15 |
| GPIO A saved | 30/31 | 31/31 | 30/31 |
| SKB C baseline | 6/6 | 6/6 | 6/6 |
| SKB C layout-aware | 7/7 | 7/7 | 7/7 |
| SKB A saved | 8/9 | 9/9 | 8/9 |

Metrici: `character_limit_compliance` pentru C, `character_500_reference_compliance` pentru A (reper comparativ), `estimated_token_limit_compliance` pentru scope `context_1024` și `context_512`. Total: 144/144 respectă contextul estimat implicit, 141/144 contextul estimat restrictiv. Limita în caractere este respectată de toate chunk-urile C; cele 3 chunk-uri A de 555 caractere depășesc doar reperul comparativ și bugetul restrictiv.

M1 nu a fixat un număr de tokeni. Configurația adoptată pentru M2 este total 2048, cu 512 instrucțiuni/metadate, 512 răspuns și 1024 informație; alternativa total 1024 cu rezerve 256 + 256 lasă 512. Estimator: numărul de octeți UTF-8 drept proxy conservator, nu tokenizer real. Testul sintetic cu un cuvânt de 600 caractere depășește limita C la layout-aware, dar respectă bugetul estimat 1024; un cuvânt de 1100 depășește ambele limite. Nu există benchmark RAM, model ales ori validarea contextului total cu multiple chunk-uri; afirmația despre funcționarea pe 8 GB nu este demonstrată.

## Verificări manuale, teste și reproducere

Jurnalul `student_c/ai-log/student_c.md` consemnează verificarea tabelului TMR pe paginile 3–4 (toate cele 50 de celule), analiza exemplelor GPIO/SKB și a diferențelor GPIO, precum și verificarea rândului STATUS și a intervalului secțiunii 4 TMR. Nu se pretinde audit vizual complet al tuturor celulelor GPIO/SKB sau al gold-ului de chunking: acesta din urmă a fost propus cu AI și confirmat automat în stratul textual al PDF-urilor, nu etichetat integral manual. Marcajele manuale A/B au propria proveniență.

După organizarea testelor de fault injection și adăugarea celor opt teste suplimentare, am executat local toate cele 98 de teste prin python run_student_c.py --with-tests. Toate testele au trecut, iar rezultatele sunt salvate în student_c/results/m2_final_verification.txt. Am confirmat generarea automată a celor 410 rânduri din eval_m2.csv, conservarea fișierelor istorice M1 și reproductibilitatea CSV-ului și a raportului de context restrictiv prin compararea hash-urilor.

Din `student_c/`, cu dependențele instalate și A/B regenerate de colegi:

```text
python run_student_c.py --with-tests
python -m src.eval_compare
```

Scriptul rulează pe o copie temporară, regenerează ambii parametri de context și publică doar fișierele M2 după succes. Cele două rulări consecutive în copia arhivei au dat același CSV și aceleași hash-uri M2; hash-urile M1 verificate au rămas neschimbate. CSV-ul din rapoartele livrate și cel din rularea proaspătă sunt identice. Rapoartele JSON din arhivă și cele regenerate diferă la versiunea PyMuPDF și la hash-uri (CRLF/LF pentru GPIO, SKB și gold); conținutul metricilor este identic. Trebuie standardizată versiunea bibliotecii și păstrați PDF-urile ca binare, fără conversie de linii.

## Limitări și continuare

- Evaluarea directă layout-aware vs plain este demonstrată pentru păstrarea referințelor textuale, nu pentru efectul asupra celulelor extrase. Pentru final, integrarea controlată cu A/B trebuie să păstreze același gold și aceleași componente aval, variind numai chunking-ul.
- Rezultatele privind citarea completă cer secțiuni valide; verificarea semantică, scanurile și valorile moștenite necesită validare manuală. Nu se declară ținta generală de 100% citări complete atinsă.
- Următorii pași: integrarea coordonatelor și structurii A/B, control antet/subsol și cuvinte supra-limită, verificarea vizuală și extinderea gold-ului, tokenizer și benchmark CPU/peak RAM cu un model local ales de echipă, run_all comun offline. Nu s-au rulat Docling sau un LLM, acestea nu constituie rezultate experimentale.
- Fișierele, scripturile și textele M2-09 sunt realizate cu asistență AI; deciziile finale, verificarea locală și completarea jurnalului aparțin Studentului C.
