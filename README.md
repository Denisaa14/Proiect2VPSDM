# Hand-over: PDF ingestion (datasheets from three authors)

Ioana Marin (DV lead), 14.10.2026

Vrem un modul care transforma datasheet-urile in sectiuni + tabele + chunk-uri cu pagina si sectiune, ca sa poata fi citate exact.

## Ce gasiti aici
- `inputs/` - trei PDF-uri, de la trei autori, in stiluri diferite (vezi `emails/2026-10-03_scans.txt`). Unul are o pagina scanata, unul are un tabel lipit intors, unul are note de subsol.
- `seed/tmr_pages_1_2.gold.json` - structura corecta doar pentru paginile 1-2 din TMR (verificata de mine). Restul gold-ului il construiti voi.
- `common/` - schema si validatorul.

## Ce trebuie sa iasa
1. Sectiuni, tabele (inclusiv cele impartite pe doua pagini, cu celule unite sau intoarse) si chunk-uri, fiecare cu fisier + pagina.
2. Tot ce nu e text normal trebuie semnalat: pagini scanate, corecturi de mana, note pe margine, note de subsol, tabele intoarse.
3. Unde documentele se contrazic singure (tabel vs nota, tiparit vs corectura), raportati conflictul cu ambele surse; nu alegeti in tacere.
4. `DECISIONS.md`: cum ati tratat fiecare caz special si cum ati verificat (ex. ce a extras biblioteca voastra, ce ati corectat de mana).
