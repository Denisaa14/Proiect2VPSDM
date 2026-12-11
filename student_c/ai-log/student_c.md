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