# Schimbări în proces

Fiecare intrare: ce s-a schimbat, de ce, cum se vede că a funcționat și, la ediția următoare, dacă a funcționat.

## 2026-12-13, seara (ediția din 14 decembrie 2026, a treia variantă)

### R7. Pagină simplă: un font, cinci mărimi, patru culori, două feluri de carduri, cel mult 400 de cuvinte
- **Motiv:** feedbackul editorului (Robert, 13 dec. 2026, la varianta-broșură; citat întreg în `feedback.md`): prea mult text și prea puține afirmații clare; prea multe fonturi, culori, mărimi de literă și linii despărțitoare; prea multe carduri de culori diferite; date care nu țin de poveste în cardurile de sus (STOXX Europe 600); explicații tehnice; numerotări, caseta „Ce nu putem spune sigur”, surse prea lungi, prea multe date calendaristice. A cerut păstrate albastrul cu portocaliul, cardul negru și cardurile de sticlă.
- **Schimbare:** pașii 1, 4, 5 și 7 din `WORKFLOW.md`; `template/edition.css` și `template/edition.html.j2` rescrise; `content.*.json` rescrise (de la 628 / 640 la 320 / 341 de cuvinte); `scripts/render.mjs` oprește construirea peste 400 de cuvinte, peste cinci mărimi de literă sau peste trei grosimi; din `brand/fonts/` au rămas doar cele trei grosimi folosite. Regula R2 a rămas, cu limita coborâtă de la 850 la 400 de cuvinte.
- **Ce a ieșit din pagină:** rândul cu șase cifre (inclusiv STOXX Europe 600, dolarul, aurul), fișele colorate, scenariile numerotate 1–4 (au rămas două condiții „dacă… atunci” și propoziția „Ne înșelăm dacă…”), caseta „Ce nu putem spune sigur”, calendarul săptămânii (au rămas BCE și Banca Japoniei), ora-limită a cercetării și notele despre calcul (mutate în `sources.md`), lista lungă de surse.
- **Criteriu de reușită:** editorul nu mai semnalează fonturi, culori, mărimi sau linii în plus și nu mai cere scos text; la ediția următoare șablonul se folosește neschimbat și construirea trece verificările fără excepții.
- **Verificare la ediția următoare:** de făcut.
- **Neconfirmat:** „un font nespecific EconoBeats” a fost înțeles ca etichetele cu majuscule spațiate și amestecul de grosimi, pentru că familia folosită era deja Geist, fontul platformei. Dacă editorul a vrut altceva, regula se corectează. („Orange neon” fusese înțeles ca portocaliul platformei; editorul l-a corectat, vezi R9.)

### R8. Un singur grafic, ușor de citit
- **Motiv:** același feedback: „grafice greu de urmărit”. Graficul avea două panouri (indicele S&P 500 și randamentul pe 10 ani, la 30 de minute, cu două evenimente marcate).
- **Schimbare:** pasul 3 din `WORKFLOW.md`; `chart_svg()` în `scripts/build.py` desenează cinci bare (variația S&P 500 în fiecare zi), cu valoarea pe fiecare, ziua despre care e ediția în portocaliu și o singură notă („Fed majorează dobânda”).
- **Criteriu de reușită:** graficul se înțelege fără legendă și fără textul de lângă el; editorul nu mai cere simplificarea lui.
- **Verificare la ediția următoare:** de făcut.

### R9. Portocaliu neon
- **Motiv:** feedbackul editorului (Robert, 13 dec. 2026, la a treia variantă): „fă portocaliul mai aprins, neon”. La varianta dinainte am păstrat portocaliul platformei, `#F5871E`, și l-am întrebat dacă îl vrea mai aprins.
- **Schimbare:** `--acc` în `template/edition.css` și bara portocalie din `chart_svg()` (`scripts/build.py`) sunt `#FF6A00`; titlul portocaliu și butonul de abonare au o lumină discretă în jur, doar pe fondul negru. Pasul 7 din `WORKFLOW.md`.
- **Criteriu de reușită:** editorul acceptă nuanța; dacă o vrea și pe site sau pe platformă, se schimbă acolo separat (newsletterul e singurul loc cu această valoare).
- **Verificare la ediția următoare:** de făcut.

### R1, R2: starea după a treia variantă
- **R1 (aspect de broșură):** păstrat ca idee (copertă, carduri, îndemn la abonare), dar varianta cu multe fișe colorate, cifre mari în trei culori și scenarii numerotate nu a trecut de editor. Detaliile sunt acum în R7.
- **R2 (cinci minute):** criteriul nu a fost îndeplinit la 630 de cuvinte („ai prea mult text, nu se înțelege mare lucru”). Limita e acum 400.

## 2026-12-13 (ediția din 14 decembrie 2026, prima)

### R1. Aspect de broșură, comercial
- **Motiv:** feedbackul editorului (Robert, 13 dec. 2026, la prima variantă): „Trebuie să fie mai comercială, cu design de broșură”. Prima variantă era o pagină densă, de raport: bandă de titlu, două coloane de text la 7,75 pt, tabel de scenarii.
- **Schimbare:** pasul 7 din `WORKFLOW.md`; `template/edition.html.j2` și `template/edition.css` refăcute (copertă, cifre mari, fișe, casetă „Ce urmărești”, îndemn la abonare cu textele site-ului).
- **Criteriu de reușită:** editorul acceptă aspectul fără să ceară alt format; la ediția următoare șablonul se folosește neschimbat.
- **Verificare la ediția următoare:** de făcut.

### R2. Cinci minute de citit, totul de înțeles
- **Motiv:** feedbackul editorului (Robert, 13 dec. 2026): „Trebuie să o citești în 5 minute și să înțelegi tot”. Prima variantă avea în jur de 900 de cuvinte și termeni neexplicați (RPO, puncte de bază, proiecție mediană).
- **Schimbare:** pasul 5 din `WORKFLOW.md` (limită de 850 de cuvinte, termeni explicați pe loc, fără abrevieri de specialitate); `scripts/render.mjs` numără cuvintele și oprește construirea peste limită. Ediția din 14 decembrie are 628 de cuvinte în engleză și 640 în română.
- **Criteriu de reușită:** un cititor fără pregătire financiară poate spune, după o singură lectură, ce a mișcat piețele, ce urmărește și ce rezultat ar schimba așteptările; nicio întrebare de tipul „ce înseamnă X?” de la editor sau cititori.
- **Verificare la ediția următoare:** de făcut.

### R3. Cifrele din text se calculează, nu se tastează
- **Motiv:** observație proprie la producție: aceeași cifră apărea în rândul de sus, în text și pe grafic, cu risc de nepotrivire la fiecare rescriere; 23,25 se rotunjea diferit în două locuri.
- **Schimbare:** `figures()` și `fill()` în `scripts/build.py`; rotunjire unică în `fmt()`.
- **Criteriu de reușită:** nicio diferență între text, rândul de cifre și grafic la verificarea din pasul 6.

### R4. „Piața se aștepta deja” doar cu un indicator observabil
- **Motiv:** cerința din brief (pasul 6) și o formulare din prima variantă care nu avea cifra lângă ea.
- **Schimbare:** pasul 4 din `WORKFLOW.md`.
- **Criteriu de reușită:** fiecare astfel de afirmație din ediție are indicatorul și data în `sources.md`.

### R5. Orele neconfirmate nu se publică
- **Motiv:** orele deciziilor BCE, Băncii Angliei și Băncii Japoniei nu au putut fi confirmate din paginile oficiale înainte de ora-limită.
- **Schimbare:** pasul 6 din `WORKFLOW.md`; în calendar a rămas doar ziua.
- **Criteriu de reușită:** nicio oră din ediție fără sursă oficială în `sources.md`.

### R6. Numele scripturilor
- **Motiv:** `scripts/numbers.py` ascundea modulul standard `numbers` și oprea construirea.
- **Schimbare:** redenumit `scripts/week_numbers.py`; regula e în pasul 7.
- **Criteriu de reușită:** construirea pornește dintr-un mediu curat fără erori de import.
