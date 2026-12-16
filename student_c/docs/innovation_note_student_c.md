# Draft innovation note — T02 The PDF Whisperer (Student C)

**Idee.** Fragmentarea layout-aware folosește blocurile de text și coordonatele PyMuPDF pentru a păstra paragrafe și identificatori hardware împreună. Baseline-ul împarte textul fiecărei pagini la fiecare 500 de caractere; ambele metode folosesc aceleași PDF-uri și aceeași limită nominală.

**Metodologie.** Am definit un set fix din TMR, GPIO și SKB, cu exemple propuse cu ajutor AI din documentele originale. Evaluatorul confirmă automat existența lor în stratul textual; validarea vizuală integrală nu este confirmată. Metrica principală este proporția referințelor eligibile (maximum 500 caractere după normalizarea spațiilor) păstrate integral într-un chunk. Referințele fragmentate și absente sunt distincte; concatenarea este permisă doar între fragmente consecutive ale aceleiași pagini. Referințele mai lungi sunt evaluate separat și scanul TMR este exclus din acest protocol textual.

| Document | Baseline | Layout-aware |
|---|---:|---:|
| TMR | 15/20 | 19/20 |
| GPIO | 16/20 | 19/20 |
| SKB | 7/10 | 10/10 |
| Total | 38/50 (76%) | 48/50 (96%) |

**Rezultat.** Creștere de 20 puncte procentuale, fără pierderea acoperirii (53/53 pentru ambele). Toate chunk-urile C reale respectă limita de caractere (35/35, respectiv 37/37). Avantajul observat este conservarea unităților textuale; nu este o dovadă a acurateței celulelor extrase sau a superiorității universale. Citarea completă rămâne incompletă din lipsa secțiunii în chunk-urile C. Bugetul estimat de context nu este un benchmark RAM.

**Pentru final.** Integrarea structurii A/B, evaluare end-to-end cu aceeași extracție aval, eliminarea anteturilor/subsolurilor, tratarea cuvintelor supra-limită, completarea verificării gold și benchmark cu tokenizer/model local pe laptopul țintă.

**Dovezi:** `student_c/results/eval_m2.csv` (scope eligible_single_chunk, all_references, chunking_size); detalii în `chunking_scores.json`, `citation_scores.json` și `context_budget.json`. Draft AI-assisted, verificare și aprobare finale de membrul C.
