# Integrare M1
ZIP-ul echipei este baza; member_b si jurnalul B provin din RAR. Rapoartele individuale B sunt pastrate in member_b/M1.md si member_b/DECISIONS.md. Codul A, B si C nu a fost modificat. requirements.txt a fost convertit din UTF-16 in UTF-8.

Pe Windows, din radacina proiectului: ` .\run_member_b_and_checks.bat ` (fara spatiile din jur). Scriptul instaleaza dependintele B, regenereaza rezultatele B, copiaza rezultatul TMR in results/student_b_tmr.json, ruleaza evaluatorul comun si testele. Foloseste rezultatul A deja salvat; nu regenereaza A. Scriptul Windows nu a fost executat in mediul Linux de verificare.

Verificare: 27 teste trecute; B baseline 32/152, improved 131/131 pe gold. Evaluator comun: A 3/4, B 1/1, referinte 26/26, C 6/6 pentru ambele metode. Raman 9 legaturi tabel-sectiune nerezolvate. Raportul comun docs/M1.md ramane de finalizat de echipa. Nu au fost incluse mediul virtual, istoricul Git sau cache-urile.
