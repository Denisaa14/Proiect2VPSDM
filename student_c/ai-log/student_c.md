# Jurnal de utilizare AI – Student C

**Proiect:** T02 – The PDF Whisperer  
**Etapa:** Milestone 1  
**Student:** Denisa Maria Popa

## AI-01 – Analiza cerințelor și stabilirea responsabilităților pentru M1

**Data:** 01.12.2026

**Instrument utilizat:** ChatGPT – GPT-6.2.

### Fișiere furnizate

- ProjectTopicsAutomation.pdf
- Milestone 1 Submission Guidelines.md
- README.md
- tmr_pages_1_2.gold.json

### Prompt utilizat

Sunt student în cadrul proiectului T02 – The PDF Whisperer, având rolul de Student C. În prezent lucrez la Milestone 1, corespunzător primelor două săptămâni ale proiectului.

Îți atașez documentația generală, cerințele actualizate pentru M1, fișierul README din pachetul inițial și exemplul gold furnizat de cadrul didactic.

Pe parcursul acestei conversații, doresc să respectăm următoarele reguli:

1. Analizează cerințele și fișierele furnizate înainte de a propune soluții.
2. Limitează implementările la responsabilitățile Studentului C și la cerințele M1.
3. Nu implementa funcționalități care aparțin celorlalți membri ai echipei.
4. Justifică fiecare decizie tehnică și explică alternativele.
5. Nu presupune existența unor informații care nu sunt disponibile în fișierele furnizate.
6. Propune soluții simple, modulare și reproductibile, care să permită integrarea ulterioară.
7. Pentru fiecare implementare, explică modul de verificare și oferă comenzi de rulare.
8. Nu prezenta rezultate estimate sau simulate drept rezultate experimentale.
9. Utilizează căi relative la proiect și evită dependențele de calculatorul personal.
10. Semnalează limitările soluțiilor și eventualele neconcordanțe dintre surse.

Am realizat deja, cu asistență AI și verificări locale, un baseline bazat pe extragerea simplă a textului și un prototip layout-aware bazat pe blocurile furnizate de PyMuPDF.

Pentru moment, analizează documentele atașate și identifică responsabilitățile individuale ale Studentului C, livrabilele obligatorii pentru M1 și dependențele față de ceilalți membri ai echipei.

Acordă prioritate cerințelor actualizate din Milestone 1 Submission Guidelines. Nu genera încă implementări.

### Ce am folosit din răspunsul AI

Am folosit răspunsul pentru a înțelege mai bine diferența dintre responsabilitățile mele pentru M1 și cele pentru întregul proiect. În urma analizei, am stabilit că prioritățile mele sunt baseline-ul, scriptul de evaluare pe baza seed-ului primit și realizarea testelor automate.

De asemenea, am identificat informațiile de care am nevoie de la ceilalți doi membri pentru a putea realiza evaluarea și integrarea componentelor.

### Cum am verificat răspunsul

Am comparat informațiile oferite de AI cu cerințele de la pagina 6 din ProjectTopicsAutomation.pdf și cu secțiunea Topic 2 din Milestone 1 Submission Guidelines.md.

Am discutat și structura fișierului tmr_pages_1_2.gold.json, observând că acesta conține informații despre secțiuni și despre structura unui tabel, dar nu conține valorile individuale ale celulelor.

În această etapă nu am generat cod și nu am efectuat rulări suplimentare, deoarece scopul a fost clarificarea cerințelor și stabilirea pașilor următori.

### Ce am păstrat, modificat sau amânat și de ce

- Am decis să păstrez implementarea actuală a baseline-ului și prototipul layout-aware, urmând să le verific înainte de a face alte modificări.
- Am stabilit că realizarea scorer-ului este prioritară, deoarece acesta este cerut explicit pentru M1.
- Am decis să nu extind momentan algoritmul layout-aware cu funcționalități suplimentare, deoarece acestea nu sunt obligatorii în etapa actuală.
- Nu voi calcula acuratețea individuală a celulelor folosind doar seed-ul disponibil, deoarece acesta nu conține suficiente informații pentru o astfel de evaluare.
- Am amânat stabilirea formatului final de intrare pentru scorer până la clarificarea interfețelor cu ceilalți membri ai echipei. Consider că este mai eficient să reutilizez rezultatele lor decât să implementez din nou aceleași funcționalități.

### Concluzie

Această interacțiune cu AI m-a ajutat să îmi organizez activitățile rămase pentru M1 și să delimitez mai clar partea mea de responsabilitățile colegilor. Am ales să continui cu verificarea implementării existente, realizarea testelor și dezvoltarea scriptului de evaluare, fără să complic inutil proiectul în această etapă.

## AI-02 – Analiza și verificarea implementării existente

**Data:** 02.12.2026

**Instrument utilizat:** ChatGPT – GPT-6.2. 

### Fișiere furnizate

- src/baseline.py
- src/layout_chunker.py
- experiments/inspect_pdf.py
- experiments/inspect_blocks.py
- results/baseline.txt
- results/layout_chunks.json
- tmr_datasheet_rev0.9_draft.pdf
- requirements.txt

### Prompt utilizat

Continuăm cu analiza implementării existente pentru Student C.

Îți atașez codul sursă, scripturile experimentale, rezultatele obținute local, documentul PDF utilizat și lista de dependențe.

Am implementat două metode:

- baseline: extragerea simplă a textului și împărțirea acestuia în fragmente de dimensiune fixă;
- layout-aware: extragerea pe baza blocurilor de text, cu păstrarea coordonatelor și semnalarea paginilor posibil scanate.

Doresc să verificăm critic implementarea actuală înainte de a dezvolta scorer-ul.

Analizează următoarele aspecte:

1. Corectitudinea algoritmului baseline și adecvarea sa ca metodă de referință.
2. Modul de grupare și fragmentare a blocurilor în layout-aware chunker.
3. Păstrarea referințelor către document, pagină și coordonate.
4. Diferențele concrete dintre rezultatele celor două metode.
5. Tratarea paginilor fără strat de text.
6. Reproductibilitatea implementării, inclusiv căile utilizate și dependențele.
7. Eventualele probleme care ar putea afecta predarea M1.

Pentru fiecare problemă identificată, indică fișierul, funcția sau secvența de cod relevantă și explică impactul acesteia.

Separă observațiile în trei categorii:

- probleme care trebuie rezolvate obligatoriu pentru M1;
- îmbunătățiri opționale;
- funcționalități care trebuie amânate pentru M2.

Verifică dacă rezultatele atașate susțin concluziile formulate. Dacă o observație necesită o rulare suplimentară, indică exact comanda sau testul necesar.

Nu modifica și nu rescrie momentan codul. Nu implementa scorer-ul și nu prelua responsabilitățile celorlalți membri. Doresc mai întâi un raport de analiză tehnică, bazat pe fișierele reale, pentru a putea decide ce modificări sunt justificate.

### Ce am folosit din răspunsul AI

Am folosit analiza pentru a identifica avantajele și limitările celor două metode implementate. Am vrut să verific dacă soluția existentă este suficientă pentru M1 sau dacă sunt necesare modificări înainte de realizarea scorer-ului.

Un exemplu relevant identificat în rezultate este cuvântul PRESCALE, care este împărțit între două fragmente în baseline, dar este păstrat integral în metoda layout-aware.

Am reținut și observația referitoare la coordonate. Acestea reprezintă pozițiile blocurilor de text din PDF, nu întotdeauna poziția exactă a fiecărei porțiuni rezultate din fragmentarea unui bloc.

Analiza m-a ajutat să identific și problemele care țin de reproductibilitate, salvarea rezultatelor și organizarea fișierelor pentru predare.

### Cum am verificat răspunsul

Am comparat observațiile AI cu implementările și rezultatele pe care le obținusem anterior în VS Code.

Asistentul a raportat că a executat independent cele două funcții și a obținut 14 fragmente pentru baseline, 15 fragmente pentru layout-aware și identificarea paginii 5 ca posibilă pagină scanată. Aceste rezultate coincid cu cele obținute anterior de mine.

Asistentul a semnalat și faptul că limita de dimensiune poate fi depășită în cazul unui cuvânt foarte lung, însă acest comportament nu apare în documentul TMR analizat.

Pentru verificarea suplimentară a reproductibilității voi efectua următoarele rulări locale:

- python experiments/inspect_pdf.py
- python src/baseline.py
- python src/layout_chunker.py
- python -m pip check
- Compararea hash-urilor fișierului layout_chunks.json după două rulări consecutive.

Rezultatele verificărilor locale suplimentare vor fi completate după executarea comenzilor.

### Ce am păstrat, modificat sau amânat și de ce

- Am decis să păstrez algoritmul baseline în forma actuală, deoarece trebuie să reprezinte o metodă simplă de referință. Fragmentarea cuvintelor este o limitare utilă pentru comparația cu metoda îmbunătățită.
- Am decis să păstrez prototipul layout-aware, deoarece rezultatele existente demonstrează avantajele utilizării blocurilor de text și ale păstrării coordonatelor.
- Am decis să salvez rezultatele baseline-ului într-un fișier text, iar pentru evaluare să reutilizez direct structura de date returnată de funcția extract_plain_chunks(), fără să introduc un export JSON suplimentar.
- Am decis să păstrez mecanismul de semnalare a paginilor posibil scanate, fără să introduc OCR în această etapă.
- Am amânat modificarea mecanismului de grupare pe baza coordonatelor și implementarea unei limite bazate pe tokeni, deoarece acestea pot fi dezvoltate în M2.
- Am decis să nu implementez separat extragerea secțiunilor și reconstruirea tabelelor, deoarece acestea reprezintă responsabilitățile colegilor.
- Am amânat modificarea căilor către documentele de intrare până când stabilim împreună structura finală a proiectului.

### Concluzie

În urma acestei analize, am decis că nu este necesară rescrierea algoritmilor existenți. Pentru M1 mă voi concentra pe testarea implementării, salvarea reproductibilă a rezultatelor și realizarea scorer-ului pe baza informațiilor disponibile în seed. Limitările prototipului vor fi documentate și tratate ulterior, în funcție de cerințele M2.

UPDATE : 
Am verificat local implementarea prin rularea scripturilor inspect_pdf.py, baseline.py și layout_chunker.py. Am regenerat fișierele de rezultate și am confirmat obținerea celor 14 fragmente pentru baseline și a celor 15 fragmente pentru metoda layout-aware, precum și semnalarea paginii 5 ca posibilă pagină scanată.

Am verificat mediul de lucru, folosind Python 3.11.5 și versiunea PyMuPDF raportată de pip. Comanda python -m pip check nu a identificat probleme între dependențele instalate.

Pentru verificarea reproductibilității am comparat hash-urile SHA256 ale fișierului layout_chunks.json după două rulări consecutive. Acestea au fost identice, ceea ce confirmă determinismul rezultatului pentru documentul și configurația utilizate.

AI-03 – Implementarea algoritmilor

Pentru partea mea, vreau să realizăm mai întâi o metodă simplă de extragere a textului, pe care să o folosim ca baseline, iar apoi să dezvoltăm o metodă îmbunătățită pentru a putea compara rezultatele.

Pentru layout-aware chunker vreau:

- să utilizăm blocurile de text, nu doar fragmentarea la fiecare 500 de caractere;
- să păstrăm paragrafele întregi atunci când dimensiunea permite;
- să utilizăm coordonatele blocurilor;
- să păstrăm referința către document și pagină;
- să semnalăm paginile scanate.

Nu vreau să implementăm încă OCR, reconstruirea tabelelor sau evaluarea completă, deoarece momentan lucrăm doar la M1.

Explică-mi codul propus și spune-mi cum pot verifica rezultatele în VS Code.

AI-04 – Testarea și justificarea deciziilor

Pe baza implementării existente, ajută-mă să verific dacă algoritmii funcționează corect și dacă rezultatele sunt reproductibile.

Vreau să realizăm teste automate pentru partea mea și să identificăm două decizii tehnice pe care le pot justifica pe baza rezultatelor reale.

Verifică fișierele baseline.txt, inspect_pdf.txt și rezultatele metodei layout-aware înainte de formularea deciziilor. Nu vreau să includem în documentație afirmații pe care nu le putem demonstra.

AI-05 – Realizarea scorer-ului

Ajută-mă să realizez scriptul de evaluare cerut pentru Student C, folosind seed-ul furnizat de profesoară și cele două metode pe care le-am implementat deja.

Vreau să reutilizăm codul existent și să calculăm scorurile în funcție de informațiile disponibile în seed, fără să presupunem existența unor date suplimentare.

Explică-mi ce reprezintă scorurile obținute și ce limitări are evaluarea. Adaugă și teste prin care să putem verifica dacă evaluatorul detectează informațiile lipsă sau incorecte.

AI-06 – Integrarea contribuțiilor colegilor

Colegii mei lucrează separat pe branch-uri diferite. Vreau să analizăm ce au implementat înainte să integrăm contribuțiile, astfel încât să nu refacem codul lor și să nu apară conflicte cu modificările mele.

Analizează fișierele și rezultatele lor reale și identifică informațiile necesare pentru completarea scorer-ului.

Vreau să comparăm secțiunile și tabelele extrase cu seed-ul primit, să verificăm referințele dintre componente și să raportăm eventualele neconcordanțe.

Nu modifica implementarea colegilor pentru a obține rezultate mai bune. Scorer-ul trebuie să reflecte rezultatele reale.

Pe parcursul dezvoltării proiectului am utilizat AI într-un mod iterativ. Am discutat cerințele, am analizat soluțiile propuse, am executat local comenzile și am transmis rezultatele pentru verificare. Unele intrări din acest jurnal sintetizează mai multe interacțiuni consecutive care au avut același obiectiv tehnic. Rezultatele experimentale prezentate provin din rulările efectuate în mediul meu de lucru.

## M2 – Prompt 02: Adaptarea căilor după reorganizarea repository-ului

**Data:** 15.12.2026

**Context:** În urma reorganizării proiectului, documentele și resursele comune au fost mutate în directorul `shared/handouts/`. La prima rulare a testelor am obținut 10 teste trecute și 3 teste eșuate din cauza căilor incorecte către documentul TMR.

**Scop:** Identificarea unei soluții simple pentru actualizarea căilor, fără modificarea algoritmilor implementați la M1.

**Prompt:**  
[Continuăm proiectul T02 – The PDF Whisperer, în rolul de Student C, pentru Milestone 2.

După predarea M1, repository-ul a fost reorganizat în directoarele shared, student_a, student_b și student_c. Doresc să continui dezvoltarea pe baza implementării existente, fără să refac proiectul de la zero și fără să preiau responsabilitățile colegilor.

Îți atașez documentația proiectului, cerințele M1 și M2 și arhiva versiunii actuale a repository-ului.

Înainte de implementarea unor funcționalități noi, vreau să verific critic codul existent.

Analizează următoarele aspecte:
1. Verifică dacă implementarea Studentului C poate fi rulată dintr-o clonare nouă a repository-ului. Identifică problemele de import, căile incorecte, fișierele lipsă și dependențele necesare.
2. Analizează funcțiile din baseline.py, layout_chunker.py și scorer.py și stabilește ce componente pot fi reutilizate pentru M2 și ce limitări trebuie remediate.
3. Verifică dacă funcția check_text() poate considera corectă o informație extrasă din alt document, atunci când textul și pagina coincid. Propune un experiment minimal prin care pot verifica independent acest comportament.
4. Verifică modul în care layout_chunker.py respectă limita de dimensiune în cazul unui cuvânt care depășește 500 de caractere.
5. Analizează datele gold existente și evaluatorul Studentului B. Explică dacă acestea sunt suficiente pentru o comparație echitabilă a acurateței celulelor între baseline și layout-aware. Verifică în special dacă numitorul metricii este comparabil pentru ambele metode.
6. Identifică datele și interfețele necesare din contribuțiile Studenților A și B pentru realizarea evaluatorului M2.
7. Separă activitățile pe care le pot realiza independent de cele care necesită finalizarea componentelor colegilor.
Pentru fiecare problemă identificată, prezintă:
- fișierul, funcția și liniile relevante;
- comportamentul actual;
- comportamentul așteptat;
- dovada sau metoda de verificare;
- impactul asupra cerințelor M2;
- o propunere minimală de remediere.
Separă rezultatele efectiv măsurate de observațiile rezultate doar din analiza statică a codului. Dacă anumite experimente nu pot fi efectuate din cauza lipsei documentelor originale, declară explicit această limitare.

Nu genera momentan implementarea completă și nu modifica fișierele. Doresc să analizez alternativele și să verific independent concluziile înainte de a decide modificările.]

**Analiza răspunsului AI și deciziile mele:**

- Am acceptat păstrarea variabilei `ROOT` pentru directorul individual și introducerea variabilei `HANDOUTS` pentru accesarea resurselor comune.
- Am ales să nu introduc un fișier suplimentar de configurare, deoarece soluția propusă este suficientă pentru structura actuală.
- Am păstrat algoritmii, importurile și aserțiunile din teste neschimbate.
- Am utilizat temporar rezultatele colegilor de la M1, pentru a putea reproduce evaluarea anterioară.

**Verificare practică:**

Am verificat existența documentului PDF, a fișierului gold și a rezultatelor colegilor prin comanda `Test-Path`. Toate cele patru verificări au returnat `True`.

La prima încercare de remediere, testele continuau să utilizeze calea veche. Am identificat problema din mesajele de eroare, am verificat variabila `PDF_PATH` din `test_student_c.py` și am corectat-o.

Am corectat și declararea variabilei `pdf_path` din `inspect_blocks.py`.

După aceste modificări, am obținut 13 teste trecute din 13, în 0,22 secunde. Am rulat individual scripturile și am confirmat reproducerea rezultatelor M1: 14 chunk-uri pentru baseline, 15 pentru layout-aware, identificarea paginii scanate 5 și scorul textual 6/6 pentru ambele metode.

**Dovezi:**

- `results/m2_before_paths.txt`
- `results/m2_paths_attempt1.txt`
- `results/m2_after_paths.txt`
- `results/layout_chunks.json`
- `results/score_seed.json`

**Limitări:** Evaluarea structurală utilizează încă rezultatele salvate la M1. Cele 9 legături tabel–secțiune nerezolvate vor fi investigate în etapa de integrare M2.

**Concluzie:** Am validat practic soluția propusă de AI, fără să modific algoritmii existenți. Proiectul poate continua pe noua structură a repository-ului.

PROMPT 03:
Am finalizat etapa de adaptare a căilor după reorganizarea repository-ului. Am verificat local toate scripturile Studentului C și am obținut 13 teste trecute din 13, înainte de sincronizarea cu ultimele modificări ale colegilor.

Am reprodus următoarele rezultate M1:

- Baseline: 14 chunk-uri.
- Layout-aware: 15 chunk-uri.
- Pagina scanată identificată: 5.
- Acoperire textuală: 6/6 pentru ambele metode.
- Evaluarea secțiunilor Studentului A: 3/4.
- Evaluarea tabelelor Studentului B: 1/1.
- Referințe interne consistente: 26/26.
- Legături tabel–secțiune nerezolvate: 9.

Atașez versiunea actualizată a repository-ului.

Pe baza cerințelor originale ale proiectului, a documentului Milestone 2 și a implementării actuale, vreau să proiectăm protocolul de evaluare pentru Studentul C înainte de a modifica algoritmii.

Te rog să analizezi:

1. Ce metrici existente sunt adecvate și ce limitări prezintă.
2. Cum putem măsura corect acuratețea celulelor din tabele pentru baseline și metoda îmbunătățită, utilizând aceleași exemple gold și reguli de evaluare.
3. Cum putem verifica dacă citările indică documentul, pagina, secțiunea și informația corectă, nu doar dacă referințele sunt consistente intern.
4. Cum putem măsura avantajele chunking-ului layout-aware față de împărțirea fixă la 500 de caractere.
5. Cum putem defini și verifica un buget de context, ținând cont de constrângerea de 8 GB RAM, fără a confunda dimensiunea contextului cu memoria consumată.
6. Ce exemple gold suplimentare trebuie verificate manual în documentele originale.
7. Ce teste pozitive și negative sunt necesare pentru validarea evaluatorului.
8. Ce date trebuie incluse în raportul CSV pentru a permite o comparație reproductibilă între metode.

Pentru fiecare metrică propusă, precizează definiția, formula, datele necesare, un exemplu simplu de calcul, limitările și modalitatea prin care pot verifica manual rezultatul.

Separă clar responsabilitățile Studentului C de cele ale Studenților A și B. Verifică dacă rezultatele lor actuale permit calcularea metricilor și semnalează informațiile care lipsesc, fără să presupui că implementările lor sunt finalizate.

Nu genera încă o implementare completă. Vreau întâi să analizez variantele, să aleg metricile justificate și să stabilesc un plan incremental de implementare.

Nu inventa rezultate experimentale sau praguri de acceptare care nu sunt specificate în cerințele proiectului.
În urma sincronizării repository-ului cu modificările colegilor, am verificat din nou local cele 13 teste ale Studentului C. Toate au trecut, în 0,42 secunde.

Am identificat în arhiva actualizată rezultate pentru toate cele trei PDF-uri, atât pentru Studentul A, cât și pentru Studentul B.

Am observat următoarele aspecte care necesită analiză:

- Raportul `student_b/results/section_links_b.json` utilizează încă secțiuni marcate ca M1_snapshot.
- Raportul `student_b/results/eval_m2_b.csv` conține evaluări ale celulelor în care numitorul diferă între baseline și improved pentru GPIO. Analizează justificarea acestei diferențe și dacă metodologia este adecvată.
- Scorer-ul Studentului C evaluează încă explicit documentul TMR.
- Rezultatele integrate raportate anterior trebuie considerate rezultate de referință M1, nu rezultate M2 actualizate.

Te rog să identifici ce componente existente pot fi reutilizate pentru evaluatorul Studentului C, astfel încât să evităm duplicarea implementărilor colegilor. Justifică eventualele modificări necesare și diferențiază evaluarea structurală de verificarea efectivă a corectitudinii informației din PDF.

DECIZIA MEA :
Înainte de a accepta recomandarea AI privind modificarea evaluatorului, am verificat local comportamentul funcției check_text() prin două exemple sintetice.

Am constatat că funcția acceptă atât un fragment provenit din alt document, cât și o referință textuală formată exclusiv din spații. În ambele situații, rezultatul returnat a fost matched=True.

Aceste verificări confirmă existența unor potriviri fals pozitive. Am decis să corectez evaluatorul înainte de dezvoltarea metricilor suplimentare, deoarece o evaluare comparativă corectă depinde de validitatea verificărilor existente.


## M2 – Prompt 04: Corectarea evaluatorului textual

**Context:** În urma analizei protocolului de evaluare M2, am identificat două situații în care funcția `check_text()` putea produce rezultate fals pozitive: identificarea unui text din alt document și acceptarea unui text de referință gol.

**Scop:** Eliminarea acestor probleme înainte de implementarea metricilor noi, fără afectarea algoritmilor de fragmentare existenți.

**Prompt:**  
[Am analizat protocolul de evaluare propus și am decis să încep cu remedierea funcției check_text(), înainte de implementarea metricilor noi sau modificarea algoritmului layout-aware.

Am efectuat local două experimente cu implementarea actuală:

1. Am căutat textul „Overview” pe pagina 2 într-un chunk provenit din documentul GPIO. Funcția a returnat matched=True, deși intenția evaluării era verificarea documentului TMR.
2. Am căutat un text format exclusiv din spații. Funcția a returnat din nou matched=True.

Aceste experimente confirmă că evaluatorul actual poate produce rezultate fals pozitive.

Vreau să corectăm strict această problemă, respectând structura și stilul codului existent.

Cerințe:

- Modifică funcția check_text() astfel încât identitatea documentului așteptat să fie un parametru explicit și obligatoriu.
- Verifică simultan documentul, pagina și prezența textului.
- Tratează explicit textele de referință goale sau formate exclusiv din spații, fără a le considera potriviri valide.
- Un chunk cu metadate obligatorii lipsă nu trebuie considerat o potrivire validă.
- Actualizează toate apelurile funcției din score_chunks(), utilizând câmpul file din fișierul gold.
- Păstrează metoda existentă de normalizare și calculul acoperirii textuale.
- Actualizează datele sintetice ale testelor existente pentru noua semnătură a funcției, fără să relaxezi aserțiunile.
- Adaugă teste pozitive și negative pentru document corect, document greșit, text gol și metadate lipsă.
- Verifică faptul că un document corect nu este confundat cu alt document care conține același text pe aceeași pagină.

Indică exact fișierele și funcțiile care trebuie modificate, explică motivul fiecărei modificări și prezintă comenzile de verificare.

Nu modifica baseline.py, layout_chunker.py, implementările colegilor sau metricile structurale existente. Nu introduce biblioteci noi.

Obiectivul acestei etape este eliminarea potrivirilor fals pozitive și păstrarea comportamentului corect al evaluatorului M1, nu implementarea integrală a scorer-ului M2.]

**Analiza răspunsului AI și deciziile mele:**

- Am acceptat introducerea parametrului obligatoriu `expected_file` pentru verificarea identității documentului.
- Am acceptat respingerea textelor de referință goale și a chunk-urilor cu metadate obligatorii lipsă.
- Am păstrat metoda existentă de normalizare și formula de calcul a acoperirii textuale.
- Am verificat și completat fragmentele de cod primite, deoarece unele erau incomplete.
- Am păstrat aserțiunile testelor existente și am adăugat cinci teste noi de regresie.
- Am decis să nu modific algoritmii baseline și layout-aware în această etapă.

**Verificare practică:**

Înainte de modificare, am reprodus local cele două potriviri fals pozitive.

După implementare, am obținut:

- 14/14 teste ale scorer-ului trecute în 0,14 secunde.
- 18/18 teste Student C trecute în 0,26 secunde.
- Acoperire textuală baseline: 6/6.
- Acoperire textuală layout-aware: 6/6.

Am comparat hash-urile rapoartelor generate înainte și după modificare, pentru aceleași date de intrare. Rezultatul comparației a fost `True`, ceea ce confirmă păstrarea rezultatelor pentru setul evaluat.

**Dovezi:**

- `results/m2_check_text_tests.txt`
- `results/m2_check_text_score.json`

**Limitări:** Modificarea nu verifică încă apartenența informațiilor la secțiunea corectă, coordonatele citărilor sau acuratețea celulelor.

**Concluzie:** Am eliminat cazurile fals pozitive identificate și am validat prin teste comportamentul evaluatorului înainte de extinderea acestuia pentru M2.

## M2 – Prompt 05: Evaluarea acurateței celulelor

**Scop:** Implementarea unei metrici de evaluare a celulelor din tabele, utilizând rezultatele Studentului B și un numitor fix, determinat exclusiv de datele gold.

**Prompt:**  
[Am finalizat corectarea evaluatorului textual și am verificat local toate cele 18 teste Student C, care au trecut cu succes. Raportul evaluării existente a rămas identic înainte și după modificare.

Următoarea etapă este implementarea evaluării acurateței celulelor din tabele.

Am analizat fișierele Studentului B, `gold/examples.json` și `evaluate.py`. Gold-ul actual conține trei tabele, cu 50 de celule pentru TMR, 63 pentru GPIO și 3 pentru SKB.

Am observat că evaluatorul existent utilizează zip_longest pentru a penaliza diferențele de structură. Vreau să păstrez această evaluare a Studentului B, dar să implementez în evaluatorul Studentului C o metrică complementară cu numitor fix, determinat exclusiv de celulele gold, și cu raportarea separată a abaterilor.

Cerințe:

1. Creează un modul simplu, `student_c/src/table_scorer.py`, fără biblioteci suplimentare.
2. Separă identificarea și alinierea tabelelor de funcția care compară matricele de celule.
3. Reutilizează conceptual mecanismul de identificare a tabelelor și continuărilor din evaluatorul B. Verifică și identitatea documentului. Nu selecta tabelul în funcție de numărul valorilor care coincid cu gold-ul.
4. Calculează acuratețea prin raportarea numărului celulelor gold corecte la numărul total de celule gold.
5. Raportează separat celulele incorecte, lipsă și suplimentare, cu poziția lor și valorile relevante.
6. Diferențiază o celulă goală, prezentă în tabel, de o celulă absentă.
7. Compară valorile hardware exact, fără normalizări care ar putea ascunde diferențe semnificative.
8. Utilizează rezultatele salvate baseline și improved din `student_b/out/` pentru toate cele trei PDF-uri, fără să rulezi sau să modifici extractorul B.
9. Tratează explicit tabelele lipsă și identificările ambigue, fără să inventezi potriviri.
10. Adaugă teste sintetice în `student_c/tests/test_table_scorer.py` pentru valori corecte, valori greșite, celule lipsă, celule suplimentare, celule goale, document greșit și tabele împărțite între pagini.
11. Propune salvarea rezultatelor detaliate într-un fișier JSON separat, în `student_c/results/`.

Păstrează implementarea simplă și ușor de explicat. Prezintă integral codul noilor funcții, testele și comenzile de verificare.

Nu modifica fișierele Studentului B, algoritmii baseline și layout-aware ai Studentului C sau evaluatorul textual deja validat.

Această etapă trebuie prezentată ca evaluare a rezultatelor extractorului de tabele B, nu ca demonstrație directă a avantajului algoritmului de chunking C. Evaluarea păstrării celulelor și rândurilor după chunking va fi tratată separat.

Nu declara rezultatele experimentale confirmate înaintea rulării și nu considera gold-ul complet validat manual dacă au fost verificate numai câteva celule.
Am confruntat exemplul gold pentru tabelul TMR cu documentul original, pe paginile 3 și 4. Toate cele 50 de celule de date corespund valorilor din PDF.

Am observat că tabelul continuă pe pagina următoare și că antetul este repetat. Evaluatorul trebuie să compare cele zece rânduri de date ca parte a aceluiași tabel logic, fără să numere antetul repetat drept rând suplimentar.

Această verificare justifică reutilizarea exemplului gold pentru TMR în evaluarea M2.
]

**Analiza răspunsului AI și deciziile mele:**

- Am acceptat implementarea unui modul separat, `table_scorer.py`, fără modificarea extractorului Studentului B.
- Am ales numitorul gold fix pentru comparabilitatea rezultatelor.
- Am decis să raportez separat celulele incorecte, lipsă și suplimentare.
- Am păstrat compararea exactă a valorilor hardware, fără normalizări suplimentare.
- Am acceptat compararea pozițională, documentând limitarea acesteia în cazul deplasării rândurilor.
- Am completat fragmentele de cod incomplete din răspunsul AI și am verificat implementarea local.

**Verificare manuală a datelor gold:**

Am analizatcele trei exemple gold :

- TMR, paginile 3–4: 50 de celule, tabel continuat între pagini.
- GPIO, pagina 5: 63 de celule, tabel rotit și valori moștenite din celule unite.
- SKB, pagina 1: 3 celule din tabelul parametrilor.

Am confirmat concordanța exemplelor analizate cu documentele originale. În GPIO am păstrat distincția dintre valoarea curentă și modificarea propusă pentru versiunea viitoare.

**Rezultate experimentale:**

| Document | Baseline B | Improved B |
|---|---|---|
| TMR | 50/50 | 50/50 |
| GPIO | 1/63 | 63/63 |
| SKB | 3/3 | 3/3 |

Pentru GPIO baseline au fost identificate 41 de celule incorecte, 21 de poziții lipsă și 18 poziții suplimentare. Am verificat manual exemple de abateri prin inspectarea raportului JSON.

Am obținut 12/12 teste noi trecute și 30/30 teste Student C trecute în 0,40 secunde.

**Dovezi:**

- `results/table_scores.json`
- `results/m2_table_tests.txt`

**Limitări:** Evaluarea acoperă trei tabele de referință, nu toate tabelele documentelor. Rezultatele măsoară acuratețea extractorului Studentului B, nu avantajul algoritmului meu de chunking.

**Concluzie:** Am implementat și validat o metrică reproductibilă pentru acuratețea celulelor, păstrând separat abaterile structurale și valorile incorecte.

### M2-06 – Evaluarea corectitudinii citărilor
PROMPT : [Am finalizat implementarea evaluatorului de celule pentru M2. Am obținut 30/30 teste Student C trecute și am verificat rezultatele pentru toate cele trei PDF-uri. Am documentat deciziile tehnice și am actualizat repository-ul.

Următoarea etapă este implementarea evaluării acurateței citărilor.

Analizează structura actuală a proiectului, schema source.schema.json, rezultatele Studentului A, rezultatele Studentului B și chunk-urile generate de Studentul C.

Vreau să dezvoltăm un modul separat, student_c/src/citation_scorer.py, care să permită verificarea citărilor în raport cu documentele PDF originale.

Cerințe:

1. Verifică identitatea documentului, pagina indicată, existența citatului și referința către secțiune.
2. Compară textul citat cu textul din PDF, utilizând o normalizare conservatoare a spațiilor, fără modificarea valorilor hardware.
3. Separă existența secțiunii și validitatea intervalului de pagini de confirmarea apartenenței efective a informației la secțiune.
4. Verifică eventualele neconcordanțe între metadatele obiectului extras și câmpul său source.
5. Tratează explicit paginile scanate și transcrierile manuale. O citare neverificabilă automat nu trebuie considerată corectă.
6. Analizează particularitățile citatelor din rândurile tabelelor, inclusiv tabelele rotite și valorile moștenite din celule unite.
7. Diferențiază citările validate, incorecte, incomplete și neverificate. Raportează toate aceste categorii, fără eliminarea convenabilă a cazurilor problematice din numitor.
8. Separă verificarea documentului, paginii și textului (source_text_accuracy) de acuratețea citărilor complete (citation_accuracy).
9. Analizează aplicabilitatea metricilor atât pentru baseline și layout-aware C, cât și pentru rezultatele integrate ale colegilor. Nu inventa câmpuri de secțiune care lipsesc din chunk-urile actuale.
10. Adaugă teste pozitive și negative pentru verificările implementate, inclusiv document greșit, pagină greșită, citat inexistent, secțiune greșită și transcriere neverificată.
11. Generează un raport JSON separat, pentru toate cele trei PDF-uri, cu detalii suficiente pentru verificarea manuală a rezultatelor.

Reutilizează PyMuPDF și componentele existente, fără biblioteci suplimentare. Nu modifica implementările Studenților A și B, evaluatorul de celule sau algoritmii de chunking deja validați.

Păstrează implementarea simplă, modulară și ușor de explicat. Precizează ce verificări sunt automatizabile și ce situații necesită validare manuală.

Furnizează codul complet al modulului nou și al testelor, preferabil și sub forma fișierelor Python separate, pentru a evita pierderea unor fragmente la exportarea răspunsului.

Nu prezenta rezultatele propuse drept rezultate experimentale confirmate înainte de rularea efectivă.
]
#### Sugestia AI

AI a propus implementarea unui evaluator separat pentru verificarea citatelor și a referințelor la documentele PDF originale. Am separat verificarea existenței textului în document de validarea completă a citării, care include și secțiunea și consistența metadatelor.

#### Decizia mea

Am păstrat implementarea propusă în fișierul `src/citation_scorer.py`, împreună cu cele 19 teste inițiale. Am considerat utilă separarea celor două metrici, deoarece existența textului la pagina corectă nu garantează automat corectitudinea întregii citări.

#### Verificare manuală

Am verificat rândul STATUS din tabelul de registre al documentului TMR, atât în PDF-ul original, cât și în rezultatele Studentului A și ale Studentului B.

Am identificat o neconcordanță: Studentul A declară secțiunea 4 ca fiind limitată la pagina 3, deși tabelul extras de Studentul B continuă la pagina 4.

Am păstrat această neconcordanță în raport, fără să modific rezultatele colegilor.

#### Verificarea critică a codului generat

În urma verificării suplimentare, am identificat că metoda inițială de căutare textuală putea accepta un fragment din interiorul unei valori hexazecimale. De exemplu, citatul CTRL 0x1 era validat pentru textul original CTRL 0x10.

Am adăugat testul `test_partial_hex_value`, care inițial a eșuat, confirmând problema.

Am modificat implementarea pentru a verifica limitele cuvintelor în cazul citărilor structurate, utilizând biblioteca standard `re`. Am păstrat comportamentul de căutare textuală pentru chunk-urile care pot conține fragmente de cuvinte.

Am adăugat și teste pentru fragmentarea începutului unui cuvânt și pentru comportamentul chunk-urilor fără secțiune.

#### Rezultate

- 22/22 teste pentru evaluatorul de citări.
- 52/52 teste pentru întreaga implementare Student C.
- Rezultatele evaluării celor trei documente au rămas neschimbate după corecție.
- Reproductibilitatea raportului inițial a fost confirmată prin compararea hash-urilor.

#### Limitări

Evaluatorul nu validează automat transcrierile manuale ale paginilor scanate. De asemenea, verificarea citărilor complete depinde de corectitudinea structurii secțiunilor furnizate de Studentul A. Verificarea limitelor cuvintelor nu înlocuiește validarea semantică a valorilor hardware.

### M2-07 – Evaluarea fragmentării layout-aware
PROMPT: [### M2-07 — Evaluarea calității fragmentării layout-aware

Am finalizat evaluatorul de citări și verificările de regresie pentru Student C. Implementarea actuală are 52 de teste trecute, iar rezultatele au fost verificate local și publicate pe main.

Atașez versiunea actualizată a proiectului.

În această etapă doresc să evaluez contribuția algoritmică a Studentului C, comparând implementarea baseline din `baseline.py` cu metoda layout-aware din `layout_chunker.py`.

Te rog să respecți următoarele cerințe:

1. Analizează implementările existente înainte de a propune modificări. Nu rescrie algoritmii și nu modifica fișierele colegilor.

2. Definește un protocol de evaluare reproductibil, folosind aceeași limită de 500 de caractere pentru ambele metode și aceleași documente de intrare.

3. Propune un set fix de exemple gold pentru cele trei PDF-uri originale, care să includă paragrafe informative, descrieri funcționale și informații tehnice. Exemplele trebuie extrase din PDF-urile originale, nu generate din rezultatele algoritmilor. Indică documentul, pagina și textul exact pentru a le putea verifica manual. Nu selecta exemplele exclusiv pentru a favoriza metoda layout-aware.

4. Evaluează separat:
   - acoperirea informației de referință;
   - păstrarea informației complete într-un singur chunk;
   - fragmentarea informației între chunk-uri;
   - respectarea limitei de dimensiune a chunk-urilor.

5. Diferențiază informația fragmentată de informația complet absentă. Nu combina arbitrar chunk-uri din documente sau pagini diferite.

6. Tratează explicit exemplele mai mari de 500 de caractere, paginile scanate și textul care apare de mai multe ori. Justifică numitorii metricilor și eventualele excluderi.

7. Păstrează evaluarea separată de scorer-ul pentru citări și de evaluatorul de tabele. Nu introduce biblioteci suplimentare dacă nu sunt necesare.

8. Propune un modul separat `student_c/src/chunking_scorer.py`, un fișier gold independent, teste unitare și un raport JSON comparativ. Include teste pentru informații păstrate integral, fragmentate, absente și pentru documente sau pagini incorecte.

9. Dacă identifici limitări ale algoritmului layout-aware existent, raportează-le cu exemple concrete înainte de a propune modificarea acestuia. Nu modifica algoritmul în această etapă fără justificare.

10. Rulează evaluarea pe proiectul atașat, dacă mediul disponibil permite acest lucru. Separă rezultatele efectiv obținute de cele estimate. Nu presupune că layout-aware este superior dacă rezultatele nu demonstrează acest lucru.

Furnizează fișierele Python complete, setul gold propus, explicația metricilor, comenzile necesare verificării locale și limitările implementării.

Momentan nu implementăm evaluarea bugetului total de context. Aceasta va fi tratată separat în etapa următoare.
]
#### Sugestia AI

AI a propus implementarea unui evaluator separat pentru compararea metodei baseline cu metoda layout-aware, utilizând un set fix de 53 de referințe extrase din cele trei PDF-uri originale.

Metricile propuse urmăresc acoperirea informației, păstrarea acesteia într-un singur chunk, fragmentarea și respectarea limitei de dimensiune.

#### Decizia mea

Am păstrat implementarea evaluatorului în `chunking_scorer.py`, setul de referințe în `gold/chunking_examples.json` și testele aferente.

Am utilizat aceeași limită de 500 de caractere pentru ambele metode. Am exclus din calculul ratei de păstrare integrală cele trei referințe care depășesc această dimensiune, dar le-am păstrat în evaluarea acoperirii informației.

#### Verificare și analiză critică

Am analizat rezultatele pentru referința TMR-17, reprezentând rândul PRESCALE de la pagina 3.

Metoda baseline fragmentează informația între chunk-urile C011 și C012, în timp ce metoda layout-aware o păstrează integral în chunk-ul C013.

În urma verificării am identificat că evaluatorul inițial putea accepta o referință alfanumerică incompletă, inclusiv atunci când aceasta se afla la limita dintre două chunk-uri.

Am adăugat două teste de regresie, care inițial au eșuat, confirmând problema. Am modificat evaluatorul pentru a verifica limitele alfanumerice ale referințelor în textul reconstituit și pentru a identifica ulterior chunk-urile corespunzătoare.

Am ajustat și datele sintetice ale testului pentru informații repetate, astfel încât concatenarea fragmentelor să respecte separarea cuvintelor dintr-un text real.

#### Rezultate finale

- Baseline: 38/50 referințe păstrate integral, reprezentând 76%.
- Layout-aware: 48/50 referințe păstrate integral, reprezentând 96%.
- Creșterea ratei de păstrare integrală: 20 de puncte procentuale.
- Ambele metode recuperează cele 53 de referințe evaluate.
- 22/22 teste pentru evaluatorul de chunking.
- 74/74 teste pentru întreaga implementare Student C.

Rezultatele evaluării au rămas neschimbate după corecția evaluatorului.

#### Limitări și decizii

Nu am modificat algoritmii existenți de chunking. Metoda layout-aware poate depăși limita de 500 de caractere în cazul unui cuvânt foarte lung, însă toate chunk-urile generate pentru cele trei PDF-uri evaluate respectă limita.

Setul gold a fost verificat automat în raport cu stratul textual al PDF-urilor, dar nu pot considera toate exemplele validate vizual integral.

Rezultatele susțin un avantaj al metodei layout-aware pentru referințele evaluate, fără a demonstra superioritatea acesteia în toate situațiile posibile.

### M2-08 — Verificarea bugetului de context
PROMPT:

Am finalizat evaluarea chunking-ului layout-aware pentru Student C. Rezultatele sunt 76% pentru baseline și 96% pentru layout-aware privind păstrarea referințelor eligibile într-un singur chunk. Implementarea are 74 de teste trecute.

Atașez versiunea actualizată a proiectului.

Cerința profesoarei pentru Student C la M2 include verificarea dimensiunii fiecărui chunk în raport cu bugetul de context al modelului pentru un laptop cu 8 GB RAM.

Te rog să implementezi un evaluator separat, respectând următoarele cerințe:

1. Analizează documentația M1, deciziile existente și implementările actuale. Verifică dacă a fost stabilit anterior un buget numeric de context. Dacă acesta lipsește, semnalează lipsa și propune o valoare justificată, configurabilă, fără să pretinzi că a fost stabilită la M1.

2. Separă explicit numărul de caractere, numărul de tokeni și memoria RAM. Nu deduce consumul real de memorie exclusiv din lungimea textului.

3. Analizează posibilitatea unui context total de 2048 de tokeni, cu 512 rezervați instrucțiunilor și metadatelor, 512 răspunsului și 1024 informației extrase. Justifică această alegere sau propune o alternativă argumentată.

4. Dacă există un tokenizer funcțional instalat local, utilizează-l și documentează modelul corespunzător. În caz contrar, propune o estimare conservatoare, reproductibilă și offline, explicând limitele acesteia. Nu prezenta estimările drept numărători exacte de tokeni.

5. Verifică fiecare chunk generat de baseline și layout-aware pentru toate cele trei PDF-uri. Verifică separat și chunk-urile efectiv furnizate de Student A, deoarece acestea fac parte din rezultatul integrat al echipei.

6. Include un raport cu numărul de chunk-uri analizate, numărul celor conforme și neconforme, dimensiunea maximă, media și detaliile individuale pentru fragmentele care depășesc bugetul. Distinge verificarea limitei algoritmice de 500 de caractere de verificarea bugetului de context.

7. Tratează explicit limitarea deja identificată în layout_chunker.py privind cuvintele mai lungi de 500 de caractere. Nu modifica algoritmul fără justificare și nu ascunde eventualele încălcări ale limitei.

8. Adaugă teste pentru fragmente sub limită, exact la limită, peste limită, valori invalide ale configurației și text gol. Include un experiment sintetic care demonstrează că verificarea detectează un fragment deliberat supradimensionat.

9. Propune fișierele `student_c/src/context_budget.py`, `student_c/tests/test_context_budget.py` și un raport `student_c/results/context_budget.json`. Nu modifica implementările anterioare sau fișierele colegilor.

10. Rulează local verificările dacă mediul disponibil permite. Raportează numai rezultate efectiv obținute și delimitează clar concluziile despre bugetul de context de cele care ar necesita un benchmark real al memoriei RAM.

Păstrează implementarea simplă, deterministă și fără dependențe suplimentare dacă nu sunt necesare. Nu efectua descărcări automate, nu introduce un model LLM în repository și nu trece încă la raportul final M2.

Furnizează fișierele complete, justificarea deciziilor, rezultatele experimentale, limitările și comenzile pentru verificarea locală.


### M2-08 – Evaluarea bugetului de context

#### Sugestia AI

AI a propus implementarea unui evaluator separat pentru verificarea dimensiunii chunk-urilor și a încadrării acestora într-un buget estimat de context.

În documentația M1 analizată nu a fost identificată o valoare numerică explicită a bugetului de tokeni, fiind menționată doar constrângerea de 8 GB RAM.

#### Decizia mea

Am păstrat implementarea din `context_budget.py`, cu o configurație de lucru de 2048 de tokeni, dintre care 512 rezervați instrucțiunilor și metadatelor, 512 răspunsului și 1024 informației extrase.

Am utilizat numărul de octeți UTF-8 drept estimare conservatoare și reproductibilă offline. Am ales să nu introduc dependențe suplimentare sau să descarc un model LLM pentru această etapă.

Am separat verificarea limitei algoritmice de 500 de caractere de verificarea bugetului de context.

#### Verificare și analiză critică

Am rulat evaluatorul pe toate cele trei PDF-uri, pentru ambele metode ale Studentului C și pentru chunk-urile furnizate de Student A.

Pentru a verifica funcționarea evaluatorului, am repetat experimentul cu un buget mai restrictiv, de 512 tokeni estimați disponibili pentru informație.

În această configurație, trei chunk-uri ale Studentului A au depășit bugetul, în timp ce toate chunk-urile Studentului C au rămas conforme. Am salvat separat raportul experimentului alternativ în `results/context_budget_512.json`.

Am revenit ulterior la configurația implicită și am verificat reproductibilitatea prin compararea hash-urilor fișierului rezultat.

#### Rezultate

- 16/16 teste specifice bugetului de context.
- 90/90 teste pentru întreaga implementare Student C.
- 144/144 chunk-uri conforme cu bugetul estimat de 1024 de tokeni.
- 141/144 chunk-uri conforme cu bugetul estimat de 512 tokeni.
- Reproductibilitatea raportului implicit a fost confirmată.

#### Limitări

Estimatorul bazat pe octeți UTF-8 nu reprezintă o numărătoare exactă a tokenilor unui model concret și nici o limită superioară demonstrată pentru orice tokenizer.

Bugetul adoptat reprezintă o decizie experimentală pentru M2. Nu am măsurat consumul real de RAM al unui model LLM, astfel încât rezultatele nu demonstrează automat posibilitatea rulării acestuia pe un sistem cu 8 GB RAM.

### M2-09 — Centralizarea rezultatelor și finalizarea livrabilelor Studentului C
PROMPT:
Am finalizat implementarea și verificarea evaluatorilor pentru M2. Proiectul actual are 90 de teste Student C trecute, iar rezultatele au fost generate local și verificate din perspectiva reproductibilității.

Atașez versiunea actualizată a proiectului.

În această etapă doresc să finalizez strict livrabilele Studentului C, în conformitate cu documentul general al proiectelor și cu cerințele Milestone 2 — Required Results.

Te rog să respecți următoarele cerințe:

1. Analizează cerințele profesoarei și conținutul efectiv al repository-ului. Realizează o listă de verificare cu cerințele îndeplinite, parțial îndeplinite și neîndeplinite, indicând fișierele care justifică fiecare concluzie.

2. Analizează rapoartele JSON existente:
   - m2_check_text_score.json;
   - table_scores.json;
   - citation_scores.json;
   - chunking_scores.json;
   - context_budget.json;
   - context_budget_512.json.

   Verifică numele și structura efectivă a fișierelor înainte de implementare.

3. Propune un script separat, de exemplu `student_c/src/eval_compare.py`, care citește rezultatele evaluatorilor și generează automat `student_c/results/eval_m2.csv`.

   CSV-ul trebuie să conțină câte un rând pentru fiecare document, componentă, metodă și metrică, cu câmpuri care identifică numărătorul, numitorul, valoarea, unitatea și fișierul sursă.

   Nu introduce manual în cod scoruri experimentale. Nu combina metrici incompatibile și nu confunda rezultatele Studentului A sau B cu rezultatele algoritmilor Studentului C.

4. Dacă anumite comparații solicitate de profesoară nu sunt complet acoperite, semnalează explicit acest lucru. Explică în special diferența dintre validarea textuală și validarea citărilor complete, precum și faptul că evaluarea tabelelor B nu reprezintă o măsurare directă a influenței algoritmului C asupra acurateței celulelor.

5. Analizează cele 90 de teste existente și identifică testele de fault injection care demonstrează funcționarea verificărilor. Propune organizarea acestora conform cerinței `tests/test_faults*`, fără duplicarea artificială a testelor sau creșterea nejustificată a numărului acestora. Adaugă teste numai dacă există cazuri relevante neacoperite.

6. Propune cel puțin două decizii noi pentru DECISIONS.md, justificate prin fișiere concrete, comenzi și rezultate efectiv obținute.

7. Redactează contribuția Studentului C pentru docs/M2.md, incluzând responsabilitățile, punctele M1 remediate, implementările M2, rezultatele, verificările manuale, testele și limitările.

8. Redactează draftul innovation note de maximum o pagină: ideea algoritmică, baseline, metodologia, rezultate măsurate, avantajele observate, limitările și modificările propuse pentru milestone-ul final.

9. Propune un script local pentru rularea tuturor evaluatorilor Studentului C, fără acces la internet. Precizează ordinea comenzilor și dependențele față de fișierele generate de colegi. Nu modifica scripturile comune ale echipei înainte de a coordona integrarea.

   Păstrează rezultatele istorice M1 și evită suprascrierea lor cu rezultate M2.

10. Verifică dacă rezultatele experimentului alternativ de context sunt regenerabile, nu doar copiate dintr-o rulare anterioară.

11. Analizează jurnalul AI existent pentru completitudine. Nu inventa prompturi, versiuni de modele sau verificări umane care nu au avut loc. Setul gold propus cu ajutorul AI nu trebuie prezentat ca fiind etichetat integral manual.

12. Rulează scriptul și testele propuse dacă mediul disponibil permite. Raportează exclusiv rezultate efectiv obținute. Separă limitele bugetului estimat de context de absența unei măsurători reale a consumului de RAM.

Nu modifica algoritmii validați anterior și nu prelua responsabilitățile colegilor. Orice modificare necesară în directoarele comune trebuie prezentată separat, pentru coordonarea cu echipa.

Furnizează fișierele complete, destinația fiecărui fișier, comenzile necesare verificării locale și lista finală a lucrurilor care mai trebuie realizate de echipă înainte de predare.


### M2-09 — Centralizarea rezultatelor și finalizarea livrabilelor Studentului C
PROMPT:
Am finalizat implementarea și verificarea evaluatorilor pentru M2. Proiectul actual are 90 de teste Student C trecute, iar rezultatele au fost generate local și verificate din perspectiva reproductibilității.

Atașez versiunea actualizată a proiectului.

În această etapă doresc să finalizez strict livrabilele Studentului C, în conformitate cu documentul general al proiectelor și cu cerințele Milestone 2 — Required Results.

Te rog să respecți următoarele cerințe:

1. Analizează cerințele profesoarei și conținutul efectiv al repository-ului. Realizează o listă de verificare cu cerințele îndeplinite, parțial îndeplinite și neîndeplinite, indicând fișierele care justifică fiecare concluzie.

2. Analizează rapoartele JSON existente:
   - m2_check_text_score.json;
   - table_scores.json;
   - citation_scores.json;
   - chunking_scores.json;
   - context_budget.json;
   - context_budget_512.json.

   Verifică numele și structura efectivă a fișierelor înainte de implementare.

3. Propune un script separat, de exemplu `student_c/src/eval_compare.py`, care citește rezultatele evaluatorilor și generează automat `student_c/results/eval_m2.csv`.

   CSV-ul trebuie să conțină câte un rând pentru fiecare document, componentă, metodă și metrică, cu câmpuri care identifică numărătorul, numitorul, valoarea, unitatea și fișierul sursă.

   Nu introduce manual în cod scoruri experimentale. Nu combina metrici incompatibile și nu confunda rezultatele Studentului A sau B cu rezultatele algoritmilor Studentului C.

4. Dacă anumite comparații solicitate de profesoară nu sunt complet acoperite, semnalează explicit acest lucru. Explică în special diferența dintre validarea textuală și validarea citărilor complete, precum și faptul că evaluarea tabelelor B nu reprezintă o măsurare directă a influenței algoritmului C asupra acurateței celulelor.

5. Analizează cele 90 de teste existente și identifică testele de fault injection care demonstrează funcționarea verificărilor. Propune organizarea acestora conform cerinței `tests/test_faults*`, fără duplicarea artificială a testelor sau creșterea nejustificată a numărului acestora. Adaugă teste numai dacă există cazuri relevante neacoperite.

6. Propune cel puțin două decizii noi pentru DECISIONS.md, justificate prin fișiere concrete, comenzi și rezultate efectiv obținute.

7. Redactează contribuția Studentului C pentru docs/M2.md, incluzând responsabilitățile, punctele M1 remediate, implementările M2, rezultatele, verificările manuale, testele și limitările.

8. Redactează draftul innovation note de maximum o pagină: ideea algoritmică, baseline, metodologia, rezultate măsurate, avantajele observate, limitările și modificările propuse pentru milestone-ul final.

9. Propune un script local pentru rularea tuturor evaluatorilor Studentului C, fără acces la internet. Precizează ordinea comenzilor și dependențele față de fișierele generate de colegi. Nu modifica scripturile comune ale echipei înainte de a coordona integrarea.

   Păstrează rezultatele istorice M1 și evită suprascrierea lor cu rezultate M2.

10. Verifică dacă rezultatele experimentului alternativ de context sunt regenerabile, nu doar copiate dintr-o rulare anterioară.

11. Analizează jurnalul AI existent pentru completitudine. Nu inventa prompturi, versiuni de modele sau verificări umane care nu au avut loc. Setul gold propus cu ajutorul AI nu trebuie prezentat ca fiind etichetat integral manual.

12. Rulează scriptul și testele propuse dacă mediul disponibil permite. Raportează exclusiv rezultate efectiv obținute. Separă limitele bugetului estimat de context de absența unei măsurători reale a consumului de RAM.

Nu modifica algoritmii validați anterior și nu prelua responsabilitățile colegilor. Orice modificare necesară în directoarele comune trebuie prezentată separat, pentru coordonarea cu echipa.

Furnizează fișierele complete, destinația fiecărui fișier, comenzile necesare verificării locale și lista finală a lucrurilor care mai trebuie realizate de echipă înainte de predare.

#### Decizia mea și verificările locale

Am păstrat centralizatorul `eval_compare.py` și runnerul `run_student_c.py`, deoarece acestea permit regenerarea și centralizarea automată a rezultatelor M2, fără modificarea fișierelor istorice M1.

Am redenumit modulele de test conform convenției `test_faults*`, fără duplicarea testelor existente, și am adăugat cele opt teste suplimentare propuse.

Am executat local comanda `python run_student_c.py --with-tests`. Toate cele 98 de teste au trecut, iar CSV-ul generat conține 410 rânduri de metrici.

La prima comparare a hash-urilor M1 am obținut rezultatul False din cauza expresiei PowerShell utilizate. Am corectat expresia și am verificat separat fiecare fișier. Am confirmat că `score_seed.json`, `baseline.txt` și `layout_chunks.json` au rămas neschimbate.

Am verificat reproductibilitatea printr-o a doua rulare a runnerului. Hash-urile pentru `eval_m2.csv` și `context_budget_512.json` au fost identice înainte și după rulare.

Am păstrat distincția dintre rezultatele algoritmului meu și acuratețea extractorului Studentului B. Nu am prezentat estimarea bugetului de context drept măsurătoare reală a memoriei RAM.

Dovezile verificărilor sunt disponibile în `student_c/results/m2_final_verification.txt`, `student_c/results/eval_m2.csv` și în rapoartele JSON regenerate.