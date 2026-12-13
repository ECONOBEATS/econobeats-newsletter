# Schimbări în proces

Fiecare intrare: ce s-a schimbat, de ce, cum se vede că a funcționat și, la ediția următoare, dacă a funcționat.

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
