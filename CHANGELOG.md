# Schimbări în proces

Fiecare intrare: ce s-a schimbat, de ce, cum se vede că a funcționat și, la ediția următoare, dacă a funcționat.

## 2026-12-28 (Thematic Report, prima variantă: cuprul)

### R37. Un al treilea produs: raportul tematic pe 4–5 pagini, cu fotografii
- **Motiv:** cererea editorului (Robert, 28 dec. 2026): „pornește o variantă de macro-tematic report, în același stil, dar să aibă 4–5 pagini și îmbogățește-l vizual integrând imagini. Un exemplu poate fi cuprul […] vreau să dezvoltăm un tip de raport pentru tematice”.
- **Schimbare:** folderul `thematic/` (șablon, stiluri, `charts.py`, `build.py`, `render.mjs`, uneltele pentru fotografii `commons.py` și `nasa.py`), regulile în `thematic/SPEC.md`, pasul 11 în `WORKFLOW.md`. Prima temă: `thematic/editions/copper-2026-12/`, cinci pagini, în română și engleză.
- **Criteriu de reușită:** editorul recunoaște stilul Market Outlook, iar paginile nu par „text cu poze”; fiecare fotografie are autor și licență în registru; fiecare cifră are sursa în `sources.md`.
- **Verificare:** de făcut, după ce vede editorul prima variantă.

## 2026-12-27 (ediția din 28 decembrie)

Nicio regulă nouă de la editor („Fa market outlook pentru maine”). Trei schimbări în unelte, toate ale noastre:

### Săptămâna care se încheie într-o zi de sărbătoare
- **Motiv:** vineri, 25 dec. 2026, bursa din New York a fost închisă; `week_numbers.py` căuta închiderea de vineri și se oprea cu eroare.
- **Schimbare:** când vinerea (sau vinerea dinainte) nu are ședință, scriptul ia ultima închidere a S&P 500 dinaintea ei. Ediția din 28 dec. compară 18 dec. cu joi, 24 dec. `WORKFLOW.md`, pasul 9, punctul 3, spune ce se verifică de mână într-o astfel de săptămână.
- **Cum se vede că a funcționat:** `numbers.json` are `week_end_close` 2026-12-24 și patru zile la fiecare activ; cifrele se potrivesc cu relatările (S&P 500 +1,8%, Nasdaq +1,2%, Dow +2,0% după CNBC).

### `scripts/santa_study.py`: fereastra de sfârșit de an, numărată din 1950
- **Motiv:** tema ediției (R26: idee contestată, verificată cu numărătoarea noastră, printr-un script din repo).
- **Schimbare:** script nou, după modelul `rally_study.py`: randamentul fiecărei ferestre (ultimele cinci ședințe din decembrie și primele două din ianuarie), ce a urmat după cele ratate și după cele reușite (anul, următoarele 63 de ședințe), reperul (orice șapte ședințe), fereastra deschisă acum. Scrie `<ediție>/data/santa_study.json`; `build.py` îi citește cifrele ca `{ss_*}`.
- **Cum se vede că a funcționat:** 58 din 76 de ferestre pe plus (76%; Carson dă 76,3%), medie 1,25% (Admirals: 1,3%); ultimele trei: −0,9%, −0,5%, −0,1%, ca la CNBC.

### Cifre noi pentru text în `build.py`
- `{fed_hike_pct_prev}` (probabilitatea majorării cu o săptămână înainte), `{si_state_up21}`, `{si_all_up21}`, `{si_state_vol}`, `{si_all_vol}`, `{si_spx_vs_avg_abs}` (din analiza indicelui de sentiment). Edițiile vechi nu le folosesc; ediția din 21 dec. nu a fost reconstruită.

### Pagina cu istoricul indicelui de sentiment
- **Motiv:** Robert, 27 dec. 2026: „cum arata istoric sentiment index de la econobeats”, apoi, la întrebarea dacă graficul intră în repo: „Pune în repo”.
- **Schimbare:** `scripts/sentiment_history.py` + `template/sentiment_history.html` → `sentiment/econobeats-sentiment-index-istoric.html`: indicele zilnic din 27 dec. 2005 (pe perioade lungi, media pe 3 luni peste valoarea zilnică), S&P 500 dedesubt pe scară logaritmică, butoane de perioadă, valoarea zilei la cursor, tabel pe ani, ce a urmat după fiecare stare și valorile tipărite în ediții (citite din fișierul fiecărei ediții). Un singur fișier, fără cereri în afară.
- **Ce nu schimbă:** metoda indicelui și pagina newsletterului. În ediție nu apar valorile anterioare ale indicelui (cerința editorului din 13 dec.); pagina aceasta e o vedere de lucru și spune că istoricul e calculat acum, nu publicat atunci.
- **Cum se vede că a funcționat:** pagina se deschide fără erori la 1200 px și la 390 px, fără derulare laterală; valorile edițiilor (33, 42, 67) coincid cu istoricul la aceleași date.

## 2026-12-22 (produs nou: Market Update)

### R36. Formatul Market Update, aprobat
- **Decizie:** Robert, 22 dec. 2026, după exemplul pe datele zilei (R35), la întrebarea „Rămâne acesta formatul pentru Market Update?”: „Păstrează formatul”.
- **Ce înseamnă:** pagina în benzi (R32), lumina roșie (R30), explicația în pași și comparația desenată (R31), sursele doar în subsol (R33) rămân așa. `updates/2026-12-22/` e reperul pentru un raport nou, cum e ediția aprobată pentru cea de luni.
- **Ce rămâne neconfirmat:** numele „Market Update”, limita de 480 de cuvinte, lista de evenimente verificate de mână, cine trimite și până la ce oră.

### R35. Exemplul de Market Update, refăcut pe datele zilei
- **Motiv:** Robert, 22 dec. 2026, după R34: „Refă pe datele de azi”. Exemplul pe evenimentul din 15 dec. arăta o piață care între timp urcase.
- **Schimbare:** `updates/2026-12-16/` a devenit `updates/2026-12-22/`, cu datele descărcate azi (închiderea de luni, 21 dec.): S&P 500 la 7.349 (+0,7%, a patra creștere la rând, +6,6% de la minimul din 15 dec.), randamentul la 10 ani la 5,02% (prima închidere peste 5% din 8 dec.). Întrebarea: „Opresc dobânzile de 5% revenirea bursei? Credem că nu.”, cu pragul „sub 7.121 până la ediția de luni”. Pe grafic, portocaliul pornește de la minim (`chart.orange_from_low`), iar comparația din card e 15 dec. față de 21 dec. pe trei măsuri alese din conținut (`answer.compare.rows`: VIX, distanța sub maxim, randamentul la 10 ani). `update_check.py` scrie în plus `update.now`, `update.rebound_from_prior_low`, `update.spx_rises_in_a_row`, `update.y10_on_spx_record_day`.
- **Ce spune pagina despre sine:** „Exemplu, netrimis” în portocaliu și, în subsol, că la închiderea din 21 dec. niciun prag nu s-a deschis. Un raport adevărat nu s-ar fi scris azi.
- **Ce nu am pus pe pagină:** cauza creșterii de luni (relatările se contrazic: „acțiuni AI” după AP, dar producătorii de cipuri au scăzut) și explicația „Fed” pentru randamente (probabilitatea majorării din ianuarie a rămas 84%). Detalii în `updates/2026-12-22/sources.md`.
- **Lecție nouă:** schimbarea pe o zi a unui fond nu se folosește în ziua dividendului (`WORKFLOW.md`, pasul 10, „Fondurile, în ziua dividendului”): fondurile sectoriale arătau 5 din 11 în scădere, relatările unul singur.
- **Verificare:** RO 439 de cuvinte, EN 449 (limita 480); 9,5 și 10,4 mm liberi; nimic tăiat; o pagină fiecare. Ediția de luni, reconstruită dintr-o copie, e identică pixel cu pixel; `editions/` neatins.

### R34. Exemplul de Market Update spune că e exemplu și ce a urmat
- **Motiv:** Robert, 22 dec. 2026, cu graficul ediției de luni (S&P 500 la 7.301, +5,9% de la minimul de marți) alături: „e ciudat ca luni arata asa graficul si acum il prezinti ca si cum n ar fi urcat”. Exemplul e scris pe evenimentul din 15 dec., cu datele tăiate la acea zi; „Model, netrimis” era un rând gri, ușor de trecut cu vederea, așa că pagina se citea ca raportul de azi.
- **Schimbare:** lângă dată scrie în portocaliu „Exemplu pe 15 decembrie, netrimis”; nota din subsol începe cu „Exemplu de format pe evenimentul din 15 decembrie 2026, scris ulterior și netrimis. De atunci, S&P 500 a urcat cu 5,9%, la 7.301 (18 decembrie).” Conținutul exemplului nu s-a schimbat.
- **De ce exemplul e pe o zi trecută:** 15–17 dec. sunt ultimele zile în care poarta A s-a deschis; la închiderea de luni, 21 dec., nu s-a deschis (`updates/LOG.md`), deci azi nu există un eveniment pe care să se scrie un raport adevărat.
- **Lecție:** un exemplu cu date vechi se etichetează la vedere, nu în literele mici.

### R33. Market Update: sursele doar în subsol
- **Motiv:** Robert, 22 dec. 2026, despre pagina în benzi: „sursele pune le doar jos”.
- **Schimbare:** sub graficul indicelui nu mai scrie „Sursa: Yahoo Finance.” (rămâne cheia culorii), iar sub comparația din cardul negru nu mai e niciun rând; sursele sunt toate în nota din subsol, care le avea deja pe fiecare (BLS prin Reuters și CNBC, Trezoreria SUA, Yahoo Finance, Cboe, Oracle).
- **Ce nu am schimbat:** ediția de luni, unde regula lui din 13 dec. 2026 e „pune sub grafice doar sursa, foarte mică”. Confirmat de editor, 22 dec. 2026, la întrebarea dacă mut sursele jos și acolo: „Doar pe Market Update”.
- **Criteriu de reușită:** nicio sursă în altă parte a paginii decât în subsol.

### R32. Market Update: benzi pe toată lățimea, cifrele zilei pe copertă
- **Motiv:** Robert, 22 dec. 2026, după R31: „schimba formatul putin mai mult”. R31 schimbase elementele, dar scheletul era tot cel al ediției de luni (copertă cu trei carduri, două coloane).
- **Schimbare:** `template/update.html.j2` și stilurile `.update` din `template/edition.css`. Coperta: titlul, o propoziție-două (`deck`, în locul cardurilor „Ce s-a întâmplat” și „De ce”) și cele șase cifre ale zilei pe o bandă de sticlă. Corpul: trei benzi în loc de două coloane: graficul lângă explicația în patru pași; „Ce urmează” ca rând de evenimente cu dată (`next.events`, în locul cardului de pe copertă); cardul negru pe toată lățimea, cu întrebarea și răspunsul pe același rând și trei coloane dedesubt (dovada cu comparația desenată, „Față de ediția de luni”, „Ce înseamnă”).
- **Ce a rămas:** aceleași fapte, aceeași interpretare, aceleași culori și fonturi; ediția de luni e neatinsă (reconstruită pe o copie, iese identică pixel cu pixel).
- **Verificat:** RO 423 de cuvinte, EN 436; aerul dintre benzi 9,5 mm (RO) și 15,2 mm (EN); niciun text tăiat; o pagină A4 fiecare.
- **Criteriu de reușită:** editorul recunoaște raportul de urgență dintr-o privire, ca alt produs decât ediția de luni, și nu mai cere schimbarea formatului.
- **Neconfirmat:** dacă „puțin mai mult” însemna scheletul paginii (cum am înțeles) sau altceva; ordinea benzilor.

### R31. Market Update: pagină mai dinamică și explicația pe pași
- **Motiv:** Robert, 22 dec. 2026, despre model: „fa putin mai dinamic formatul, vino cu explicatie in plus si clara. Pastreaza in mare parte informatia”.
- **Schimbare (formatul):** săgeți între cele trei carduri de pe copertă; pe grafic, minimul anterior ca linie punctată cu nume (`mark` în `line_svg`); cele șase cifre ale zilei ca grilă, cu schimbarea mare, în locul tabelului (`.tiles`); răspunsul la întrebare singur pe un rând, mare; o comparație desenată în cardul negru: ziua minimului din noiembrie față de ziua de marți, pe scăderea indicelui și pe VIX (`compare_svg` în `scripts/build.py`).
- **Schimbare (explicația):** cele două paragrafe despre cauză au devenit patru pași numiți, legați între ei: cifra, ce urmează de obicei, ce a urmat de fapt, ce credem. Pasul al doilea e explicația în plus (de ce o inflație mai mare apasă de obicei pe acțiuni); pasul al treilea arată că marți nu s-a întâmplat așa.
- **Ce a rămas:** aceleași fapte și aceeași interpretare. Scoase: blocul „Ce urmărim” (Micron e în cardul „Ce urmează”, randamentul în „Ne înșelăm dacă…”) și „de aproape trei ori mai puțin” (o arată barele). Corectat: „VIX a rămas sub 30”, nu „a rămas jos” (25,4 nu e un nivel scăzut).
- **Verificat:** ambele limbi trec verificările (RO 442 de cuvinte, EN 451; coloane cu 10–16 mm liberi, niciun text tăiat); ediția de luni, reconstruită pe o copie, iese identică pixel cu pixel.
- **Criteriu de reușită:** editorul nu mai cere nici „mai dinamic”, nici „mai clar” la următorul raport.
- **Neconfirmat:** dacă cei patru pași și comparația desenată sunt ce a vrut; limita de 480 de cuvinte.

### R30. Market Update are fundalul luminat în roșu
- **Motiv:** Robert, 22 dec. 2026, după ce a văzut modelul: „fa l cu rosu”. Am înțeles întâi accentul și l-am făcut roșu; el a corectat: „ma refeream la culoarea de fundal”.
- **Schimbare:** `template/edition.css`: culoarea luminii din spatele suprafețelor negre e acum o variabilă (`--light`), albastrul siglei pentru ediția de luni și roșu (`214, 24, 32`) pe pagina `.update`. Accentul raportului a revenit la portocaliu (`UPDATE_ACC` scos din `scripts/build.py`; legenda graficului spune din nou „Portocaliu”). Ediția de luni iese identică, pixel cu pixel, cu cea de dinaintea schimbării (comparat pe o copie).
- **Criteriu de reușită:** editorul recunoaște din prima raportul de urgență față de ediția de luni și nu cere altă nuanță.
- **Neconfirmat:** nuanța și tăria roșului; dacă fundalul trebuia roșu cu totul, nu negru cu lumină roșie.
- **Lecție:** la o cerere de culoare fără obiect („fă-l cu roșu”), întreb întâi ce anume, cu o captură, în loc să aleg eu.

### R29. Un al doilea raport, la mijlocul săptămânii, doar la un eveniment semnificativ
- **Motiv:** Robert, 22 dec. 2026: „Definește încă un raport de update (emergency update) care are rol de a fi trimis la mijlocul săptămânii, dar doar atunci când avem un eveniment semnificativ care s-a petrecut și despre care un investitor trebuie să aibă răspuns atunci și interpretare.”
- **Schimbare:** `WORKFLOW.md`, pasul 10 (două porți: una măsurabilă, una a editorului; limite; pagina; pașii) și un rând nou la pasul 6. `scripts/update_check.py` (poarta A, cifrele raportului, `--history`). `scripts/week_numbers.py`: `compute` primește și alte capete decât vineri–vineri; ediția de luni dă aceleași cifre (comparat fișier cu fișier pe o copie a ediției din 21 dec.). `scripts/build.py`: folderele din `updates/` se construiesc cu `template/update.html.j2`, cu cifrele lor și cu limita de 480 de cuvinte. `scripts/render.mjs`: limita de cuvinte vine de la `build.py`. `template/edition.css`: tabelul zilei. `data/history/dgs10.csv` (randamentul la 10 ani, FRED). `updates/LOG.md`, `updates/2026-12-16/` (model, netrimis).
- **Criteriu de reușită:** editorul aprobă formatul din model; într-un an obișnuit poarta A se deschide de câteva ori, nu săptămânal (pe istoric: 3 săptămâni pe an, mediana 2003–2026); primul raport adevărat e gata în două-trei ore de la închidere și înainte de deschiderea de a doua zi.
- **Verificare la primul raport adevărat:** de făcut.
- **Confirmat de editor, 22 dec. 2026:** pragurile porții A („Păstrează pragurile”).
- **Neconfirmat (propunerile noastre, nu ale editorului):** numele „Market Update”; lista evenimentelor fără mișcare de preț; „cel mult unul pe săptămână”; ora-limită a trimiterii; structura paginii (tabelul zilei, „Față de ediția de luni”, „Ce urmărim”); limita de 480 de cuvinte; lipsa indicelui de sentiment; graficul pe trei luni în loc de șase. `fetch_data.py` a fost rulat pe un folder de probă din afara repo-ului (22 dec.), nu pe un raport trimis.
- **Lecție ieșită din construirea modelului:** cauza scrisă în ediția din 21 dec. pentru scăderea de marți („A scăzut din cauza dobânzilor”) nu se potrivește cu randamentele din acea zi, care au coborât. Ediția publicată nu se modifică; regula nouă de verificare e la pasul 6, iar constatarea e în `feedback.md`.

## 2026-12-21 (ediția din 21 decembrie 2026, cardul temei completat)

### R28. Locul liber dintr-o coloană se umple cu conținut; limita de cuvinte urcă la 540
- **Motiv:** Robert, 21 dec. 2026: „la «a fost minimul marți» mai ai loc de text”. Coloana din dreapta avea 38 mm liberi, pentru că limita de 475 de cuvinte oprea textul înaintea paginii.
- **Schimbare:** `scripts/render.mjs`: `MAX_WORDS` 475 → 540. `WORKFLOW.md`, pasul 5 și lista de verificare: peste circa 15 mm liberi într-o coloană se adaugă conținut legat de temă. `scripts/build.py`: `{rs_last_up6_abs}`. Ediția din 21 dec.: română 527 de cuvinte, engleză sub 520; locul liber: 7 mm în stânga, 9–14 mm în dreapta.
- **Criteriu de reușită:** editorul nu mai vede loc gol în carduri și nu spune că pagina are prea mult text (corectura din 13 dec., R7).
- **Verificare la ediția următoare:** de făcut.
- **Neconfirmat:** dacă 540 de cuvinte nu sunt prea multe; limita coborâse la 400 tocmai la cererea lui.

## 2026-12-21 (ediția din 21 decembrie 2026, după răspunsul editorului)

### R27. Mecanismul din spatele cauzei, într-o propoziție
- **Motiv:** Robert, 21 dec. 2026: „păstrează tema, poți pune și explicație scurtă ca de ce se crește dobânda dacă cresc așteptările de inflație”.
- **Schimbare:** `WORKFLOW.md`, pasul 5: un mecanism economic se explică într-o propoziție, la prima apariție. În ediția din 21 dec.: „Fed combate inflația scumpind creditul, ca să reducă cheltuielile, așa că investitorii se așteaptă la o nouă majorare a dobânzii”. Tema „A fost marți minimul?” e confirmată.
- **Criteriu de reușită:** un cititor fără pregătire economică poate spune de ce o cifră de inflație a coborât bursa.
- **Verificare la ediția următoare:** de făcut.

## 2026-12-21 (ediția din 21 decembrie 2026, varianta a treia)

### R26. Cauza mișcării, spusă direct; tema, o ipoteză verificată, alta decât săptămâna trecută
- **Motiv:** feedbackul editorului (Robert, 21 dec. 2026): „Ce informație spui diferit de ultimul raport? Aș vrea să răspundem mai clar la de ce a scăzut/crescut S&P 500 și să abordăm și teme mai interesante sau ipoteze controversate”.
- **Cauza:** două ediții la rând au avut aceeași teză (banii pentru centrele de date AI, dobânzile); explicația mișcării începea cu fapte, iar cauza trebuia dedusă.
- **Schimbare:** `WORKFLOW.md`: pasul 5 (paragrafele din „Market Pulse” încep cu cauza) și secțiunea nouă „Tema săptămânii” (teza se compară cu cea de săptămâna trecută; tema pornește de la o idee contestată, verificată cu o numărătoare proprie; luăm poziție, cu un prag care ne contrazice). `scripts/rally_study.py` (nou): ce a urmat după creșterile pe trei ședințe cel puțin cât cea a săptămânii, din 1950, și cine a dus creșterea; `data/history/gspc.csv` (nou). `scripts/build.py`: cifrele `{rs_*}`, `{nvda_from_low_abs}`, `{rsp_since_record_abs}`, `{spx_low_level}`, `{brent_w_abs0}`.
- **Ediția din 21 dec.:** titlu „Dobânzile au tras bursa în jos. Acțiunile AI au ridicat-o.”; tema „A fost marți minimul?”; română 473 de cuvinte, engleză sub 475.
- **Criteriu de reușită:** editorul poate spune, după o citire, de ce a scăzut și de ce a crescut indicele și care e poziția noastră; nu mai întreabă ce e diferit față de săptămâna trecută.
- **Verificare la ediția următoare:** de făcut.
- **Neconfirmat:** dacă „ipoteză controversată” înseamnă pentru editor o numărătoare ca aceasta sau o teză mai tăioasă; dacă vrea poziții atât de explicite („Credem că minimul rezistă”).

## 2026-12-20 (ediția din 21 decembrie 2026, varianta a doua)

### R25. Româna se scrie prima; interpretările, ca propoziții întregi
- **Motiv:** feedbackul editorului (Robert, 20 dec. 2026): „Interpretările merită făcute mai clare, nu sunt așa bine exprimate, iar traducerea în română e făcută prost”. A doua oară când un text în română îi sună a traducere (prima: raportul Celestica, 8 dec.).
- **Cauza:** engleza și româna au fost scrise în paralel, propoziție cu propoziție, apoi scurtate de la 527 la 475 de cuvinte tăind legăturile dintre fapte. Au rămas formule („Revenirea a corectat o vânzare exagerată”, „Teama a ieșit din opțiuni, nu și din prețuri”, „veștile bune nu mai ajung”) și calchieri („Au raportat peste așteptări”, „Piața dă 84% șanse”).
- **Schimbare:** `WORKFLOW.md`, pasul 5: româna se scrie prima, direct în română, și se citește cu voce tare; lista expresiilor de evitat, cu varianta bună; o interpretare are trei părți (ce credem, pe ce ne sprijinim, ce urmează) și se scrie întreagă; la lipsă de loc iese un fapt, nu legătura. Ediția din 21 dec. a fost rescrisă așa (română 472 de cuvinte, engleză 445).
- **Ce a ieșit de pe pagină ca să încapă:** estimarea Micron, Oracle +24%, proiecția Fed pentru 2027, fondul de tehnologie +7,8%, cifrele AAII, „în 21 din 23 de episoade”; lista completă în `editions/2026-12-21/sources.md`.
- **Criteriu de reușită:** editorul nu mai spune că româna sună a traducere; poate repeta, după o singură citire, ce credem noi despre săptămână și ce ne-ar contrazice.
- **Verificare la ediția următoare:** de făcut.
- **Neconfirmat:** dacă faptele scoase îi lipsesc; dacă „Nu credem că…” e tonul pe care îl vrea pentru interpretări.

## 2026-12-19 (ediția din 21 decembrie 2026)

### Pasul 9 din `WORKFLOW.md`: de la o săptămână la alta
- **Motiv:** cererile editorului (Robert, 19 dec. 2026): „raportul pentru săptămâna trecută rămâne acela, acum scoate raport pentru săptămâna asta” și „salvează knowledge-ul de realizare a newsletterurilor”.
- **Schimbare:** `WORKFLOW.md` are pasul 9: ediția publicată nu se mai atinge; ordinea comenzilor; capcanele la date (AAII, CFTC, calendarul Fed); sursa primară pentru companii (anexa 99.1 de pe sec.gov); ce se face cu condiția ediției trecute; reguli de scris apărute la această ediție (titlul nu repetă cifra din „Market Pulse”, măsura se numește exact); cum se alege statistica de sub indicele de sentiment; potrivirea pe pagină (carduri de cel mult patru rânduri).
- **Criteriu de reușită:** ediția următoare se poate face doar din `WORKFLOW.md`, fără conversația de acum, și prima ei variantă cere cel mult o rundă de tăieri.
- **Verificare la ediția următoare:** de făcut.

### Scripturi
- `scripts/fetch_data.py`: descarcă și RSP (S&P 500 cu ponderi egale), pentru „cât de largă a fost mișcarea”.
- `scripts/week_numbers.py`: fapte noi în `numbers.json` (minimul săptămânii față de record și urcarea de la el; ultimele trei ședințe și când a mai fost un câștig la fel de mare; cele mai bune zile ale anului; randamentul la 10 ani în ziua recordului; șansa dedusă din futures pentru următoarea ședință Fed, din lista `FOMC_DECISIONS`).
- `scripts/build.py`: nume noi pentru text (`{spx_from_low_abs}`, `{spx_low_dd_abs}`, `{ust10_record_day}`, `{fed_hike_pct}`, `{rsp_w_abs}`, `{xlk_w_abs}`, variațiile pe zile ale companiilor, `{si_vix}`, `{si_sectors_up}`, `{si_op_*}`, `{sent_bull1}`, `{sent_bear1}`).
- `scripts/sentiment_index.py`: metoda indicelui e neschimbată (versiunea 2). Două adăugiri: (1) `inputs.cftc_report_date` și `aaii_reported` numesc raportul chiar folosit în citire (înainte numeau ultimul din fișier, care poate fi prea nou pentru regula de trei zile); (2) `analysis.options_minus_prices`: episoadele în care grupa „opțiuni” e cu cel puțin 20 de puncte peste „prețuri”, iar „prețuri” e sub 30, și ce a urmat în 21 de zile.

### Verificarea schimbărilor de la ediția trecută
- **R24 (Bulls vs Bears, greutatea temei):** forma a intrat neschimbată în ediția nouă. După Oracle și Micron, săptămâna a fost de partea optimiștilor; argumentul pesimiștilor nu a fost infirmat (`feedback.md`). Contextul temei e de data aceasta un exemplu (Oracle), nu o măsură a întregii economii: de urmărit.
- **R23 (indicele de sentiment):** distanța dintre sondaje și prețuri s-a micșorat într-o săptămână, din ambele părți. Analiza de acum a avut nevoie de o statistică nouă, pentru că cea de săptămâna trecută nu mai descria citirea.
- **R21 (limita de 475 de cuvinte):** respectată (română 475, engleză 464), dar după cinci runde de tăieri.
- **R16 (un fapt o singură dată):** a prins două repetări (cifra din titlu, inflația de miercuri în card și în „Ce înseamnă”).
- Editorul nu a văzut încă ediția din 21 decembrie: nimic din ea nu e confirmat de el.

## 2026-12-13, noaptea (ediția din 14 decembrie 2026, varianta cu informație nouă)

### R24. „Bulls vs Bears” în cardul temei și greutatea temei în economie, cu fapte
- **Motiv:** feedbackul editorului (Robert, 13 dec. 2026): „poți face o secțiune de bulls vs bears says. […] este firesc să spui cât de importantă e creșterea AI în ziua de azi, cum a dus economia în cârcă, și să fie și cu facts”.
- **Schimbare:** cardul temei are acum trei părți: (1) sub întrebare, un paragraf care spune cât cântărește tema, cu două cifre cu sursă (investițiile anunțate de Amazon, Alphabet, Microsoft și Meta pentru 2026; partea din creșterea economiei SUA care vine din investițiile în tehnologie); (2) „Bulls vs Bears”: ce spun optimiștii și ce spun pesimiștii, fiecare cu faptele lui, una sub alta; (3) „Ce înseamnă”. Cele trei argumente (R13) au ieșit; faptele lor au trecut în cele două părți. `template/edition.html.j2` (`theme.context`, `theme.sides`), `template/edition.css` (`.sides`), `content.*.json`. Pașii 1, 4, 5 și 7 din `WORKFLOW.md`.
- **Fapte noi, verificate:** circa 730 mld. $ (suma estimărilor celor patru companii după rapoartele din 21–29 oct.; două tabele independente dau același interval, 720–740); circa o treime din creșterea anuală a economiei SUA în trimestrul al doilea (ING, citit la sursă; importurile scăzute); 31% din S&P 500 în șapte companii la 10 dec. (calcul propriu din fișierul zilnic al fondului SPY, State Street).
- **Ce a ieșit de pe pagină ca să încapă:** mișcarea dedusă din opțiuni la Oracle și Micron, clauza despre contractul Anthropic, propoziția „Piața a ales, nu a vândut tot”. Limita de cuvinte a rămas 475 (română 471, engleză 462).
- **Criteriu de reușită:** cititorul poate spune, după card, de ce contează tema pentru economie și care e cel mai bun argument al fiecărei părți; niciuna dintre părți nu e scrisă ca poziția noastră și nimic nu sună a recomandare.
- **Verificare la ediția următoare:** de făcut (și: care parte a avut dreptate după Oracle și Micron).
- **Neconfirmat:** forma (părțile una sub alta, nu pe două coloane: coloana are 82 mm, două coloane ar da rânduri de trei cuvinte); numele „Optimiștii” / „Pesimiștii” sub capsula „Bulls vs Bears”; albastrul pentru optimiști; alegerea estimării ING dintre mai multe (o cincime … două treimi).

### R23. Indicele de sentiment, versiunea 2: mai multe surse, o analiză, o singură citire pe pagină
- **Motiv:** feedbackul editorului (Robert, 13 dec. 2026): „fă un indicator proprietar care să fie foarte explicativ, poți folosi și skew index, vix sau altceva + statistici și sondaje. Fă o analiză în jurul indicatorului. Nu explica în newsletter cum e făcut, nu spune valorile anterioare, mai lucrează la design, nu îi pune componentele. Pune sub grafice doar sursa foarte mică”, apoi „pune 5/100 direct”.
- **Schimbare:** `scripts/sentiment_data.py` (nou) descarcă istoricul lung în `data/sentiment/`: prețuri din 2002 (Yahoo Finance: S&P 500, VIX, VIX3M, SKEW, TLT, IEF, HYG, fondurile sectoriale) și pozițiile CFTC din 2006; tabelul AAII (1987–2026) e în `aaii.csv`. `scripts/sentiment_index.py`, versiunea 2: nouă măsuri în trei grupe egale (prețuri, opțiuni, poziții și sondaje), fiecare față de ultimii ei cinci ani; calculează și statisticile analizei (cât de rară e citirea, cât de departe sunt grupele una de alta, ce a urmat în trecut). Pe pagină: „33/100”, eticheta stării, o riglă de la teamă la euforie; fără componente, fără valoarea de acum o săptămână, fără metodă; sub grafice doar sursa. Titlul secțiunii: „EconoBeats Sentiment Index”. Analiza de sub indice: prețurile arată teamă, pozițiile și sondajul încă nu; cât de rar s-a întâmplat și cum s-a închis diferența. Pașii 1, 3, 4 și 7 din `WORKFLOW.md`.
- **Ce s-a schimbat în citire:** versiunea 1 (cinci măsuri de preț, trei ani) arăta 5 din 100; versiunea 2 arată 33 din 100, „prudență”, pentru că o treime din indice vine din poziții și sondaje, care nu arătau teamă (și sunt de marți și de miercuri, dinaintea căderii de joi).
- **Ce am găsit și nu e pe pagină:** indicele nu arată încotro merge S&P 500 (corelație de rang −0,05 cu randamentul pe trei luni); arată cât de agitată e luna următoare (−0,41 cu volatilitatea). Am ales măsurile și semnele după sens, nu după ce ar fi dat cele mai bune cifre în trecut: o variantă cu alt mod de a pune SKEW dădea rezultate mai arătoase pentru citirile joase, pe puține zile, și nu am folosit-o.
- **Criteriu de reușită:** editorul acceptă metoda sau spune ce schimbă; analiza de sub indice spune de fiecare dată ceva ce nu se vede din graficul S&P 500; nicio afirmație din ea nu poate fi citită ca recomandare.
- **Verificare la ediția următoare:** de făcut (și: care parte a cedat, prețurile sau optimismul).
- **Neconfirmat:** măsurile, grupele, ponderile egale, fereastra de cinci ani, pragurile stărilor și numele sunt propunerea mea. „Sursa foarte mică” e la 7 pt, cea mai mică dintre cele cinci mărimi ale paginii; nu am adăugat o a șasea.

### R22. Indicator propriu de sentiment; explicația de sub grafic fără etichete
- **Motiv:** feedbackul editorului (Robert, 13 dec. 2026): „nu trebuie să pui lunile, nu trebuie să pui «our reading», găsește o metodă mai interesantă de a afișa investor sentiment (propun să facem un indicator proprietar EconoBeats)”.
- **Schimbare:** `scripts/sentiment_index.py` (nou): Indicele de sentiment EconoBeats, versiunea 1, de la 0 la 100, media a cinci măsuri de piață, fiecare comparată cu ultimii ei trei ani; datele în `data/sentiment_long.csv`, citirea în `data/sentiment_index.json`. `sentiment_svg()` în `scripts/build.py`: scorul, eticheta stării, citirea de acum o săptămână, scara cu patru stări și cele cinci măsuri. Bara sondajului AAII a ieșit de pe pagină; sondajul a rămas în text, ca termen de comparație. Explicația de sub grafic: două paragrafe, fără „Noiembrie.”, „Decembrie.”, „Lectura noastră.”. Graficul S&P 500 e ceva mai scund (240 în loc de 290), ca să încapă indicele. Pașii 1, 3 și 4 din `WORKFLOW.md`.
- **Criteriu de reușită:** cititorul poate spune dintr-o privire unde e sentimentul și încotro s-a mișcat într-o săptămână; editorul acceptă metoda sau spune ce măsuri vrea schimbate; aceeași metodă dă citiri care se pot urmări de la o ediție la alta.
- **Verificare la ediția următoare:** de făcut.
- **Neconfirmat:** toată metoda e propunerea mea: cele cinci măsuri, ponderile egale, fereastra de trei ani, pragurile stărilor (25 / 50 / 75), numele („Indicele de sentiment EconoBeats” / „EconoBeats Sentiment Index”). Editorul a propus doar ideea unui indicator propriu. Am înțeles „lunile” ca etichetele „Noiembrie.” / „Decembrie.” din fața paragrafelor, nu ca numele lunilor de sub grafic, care au rămas.

### R21. Graficul S&P 500 în fiecare ediție, cu explicația scăderii sub el; fără graficul pe companii
- **Motiv:** feedbackul editorului (Robert, 13 dec. 2026): „Păstrează în fiecare newsletter grafic serie de timp cu S&P 500 și evidențiată ultima săptămână pe grafic, prețul curent și last high. Foarte bun titlul de la Market Pulse. După grafic trebuie să construim explicația scăderii. Graficul cu Broadcom, Micron, Oracle etc. mi se pare inutil, scoate-l.”
- **Schimbare:** seria de timp a indicelui e element fix al fiecărei ediții (pasul 3 din `WORKFLOW.md`). Sub ea, blocul `pulse.explain` din `content.*.json` (`.explain` în șablon): noiembrie (cauza relatată a căderii și minimul, 11,6% sub maxim, calculat de `figures()` din seria graficului), decembrie (ultima săptămână) și lectura noastră. Graficul pe companii a ieșit din pagină (`week_chart` scos din conținut; `rows_svg()` și `week_chart()` rămân în script, nefolosite); variațiile Broadcom, Nvidia, CoreWeave și Nebius se spun în al treilea argument. Argumentul „Nu dobânzile au speriat piața” a trecut în explicația de sub grafic; în locul lui, în cardul temei: avertismentul Nvidia despre finanțarea partenerilor. Limita de cuvinte: 475 (era 450), pentru că un grafic a fost înlocuit cu text.
- **Criteriu de reușită:** cititorul poate spune, privind doar graficul și cele trei paragrafe de sub el, de ce a scăzut indicele din octombrie încoace; editorul nu cere înapoi graficul pe companii și nu găsește explicația prea lungă.
- **Verificare la ediția următoare:** de făcut.
- **Neconfirmat:** textul explicației e propunerea mea, editorul a spus „trebuie să construim”, nu l-a văzut încă. Căderea din noiembrie a avut mai multe cauze relatate (și alegerile din SUA, și plecarea lui Jensen Huang de la Nvidia); pagina o numește pe cea principală din relatările AP și NPR, iar „de două ori, același motiv” e lectura noastră. Limita de 475 de cuvinte și al treilea argument (Nvidia, o singură sursă secundară) sunt alegerile mele.

### R20. S&P 500 ca serie de timp
- **Motiv:** feedbackul editorului (Robert, 13 dec. 2026): „pentru S&P 500 pune grafic serie de timp”, după ce întrebase ce înseamnă „below its record” din titlul de deasupra graficului.
- **Schimbare:** `line_svg()` și `index_chart()` în `scripts/build.py` (închiderile zilnice din `data/daily.csv`, șase luni; maximul și ultima închidere numite pe grafic; săptămâna ediției în portocaliu); `"kind": "line"` în `content.*.json`. Barele pe zile (`days_chart()`) rămân în script pentru o ediție care are nevoie de ele. Titlul spune „sub maximul din octombrie”. Cifra de joi (−2,9%) și ziua fără mișcare a deciziei Fed au trecut în primul argument. Pasul 3 din `WORKFLOW.md`.
- **Criteriu de reușită:** cititorul vede pe grafic de unde vine „9,6% sub maxim” fără să citească textul; editorul nu cere înapoi barele pe zile.
- **Verificare la ediția următoare:** de făcut.
- **Neconfirmat:** perioada de șase luni e alegerea mea (arată maximul din octombrie, căderea din noiembrie și săptămâna trecută); editorul nu a spus ce perioadă vrea.

### R19. Cardul negru fără albastru în colțul din dreapta sus
- **Motiv:** feedbackul editorului (Robert, 13 dec. 2026): „cardul negru din mijloc dreapta: scoate albastrul din colțul dreapta sus”. La „scoate nuanța din colțul de sus stânga al cardului negru” păstrasem lumina din dreapta sus, ca interpretare a mea; nu o voia nici pe aceea.
- **Schimbare:** `.card::before` în `template/edition.css` are doar lumina de la mijlocul marginii stângi în jos; pasul 7 din `WORKFLOW.md`.
- **Criteriu de reușită:** editorul nu mai cere schimbări la lumina cardului negru.
- **Verificare la ediția următoare:** de făcut.

### R18. Cardurile de sticlă fără „Săptămâna trecută” / „Săptămâna aceasta”
- **Motiv:** feedbackul editorului (Robert, 13 dec. 2026): „nu trebuie să menționezi «săptămâna trecută» / «săptămâna aceasta», că se înțelege din timpul verbal”.
- **Schimbare:** eticheta de deasupra numelui temei a ieșit din `template/edition.html.j2`, din `template/edition.css` și din `content.*.json`; pasul 7 din `WORKFLOW.md`. Cardul începe cu numele temei.
- **Criteriu de reușită:** fără etichetă, cititorul înțelege din verb ce s-a întâmplat și ce urmează („a urcat”, „a oprit”, „raportează luni și joi”); editorul nu cere eticheta înapoi.
- **Verificare la ediția următoare:** de făcut.

### R16. Fiecare bloc aduce un fapt nou; newsletterele altora, ca listă de control
- **Motiv:** feedbackul editorului (Robert, 13 dec. 2026): „mi se pare că nu e suficientă informație nouă și de calitate în acest newsletter, încearcă să te mai inspiri și din alte newslettere”. Varianta dinainte spunea aceleași două fapte (Fed a majorat dobânda, Nscale a oprit un șantier) de patru ori: în titlu, în carduri, în titlul din stânga și în raționament.
- **Schimbare:** pașii 1, 3, 4, 5 și 7 din `WORKFLOW.md`. Am citit previzualizările săptămânii (Cboe, Finimize, Earnings Whispers, Chip Dispatch, MLQ, Company Chronicle și altele; lista în `sources.md`) ca listă de control și am verificat la sursa lor faptele care lipseau. Pe pagină au intrat: inflația din noiembrie (3,7%, în linie), cei 30 mld. $ pe care Nscale îi mai are de strâns, garanțiile întârziate ale Nvidia, contractul Anthropic (circa 45 mld. $), rezultatele Broadcom din aceeași zi (vânzări de cipuri AI de peste trei ori mai mari, estimarea pentru 2027 ridicată de la 115 la 125 mld. $), consensul pentru Oracle (21,3 mld. $) și Micron (61,8 mld. $), banii cheltuiți de Oracle peste ce i-a adus activitatea (5 mld. $), mișcările deduse din opțiuni (circa 14%), VIX (20,7 → 26,2), toate cele 11 sectoare în scădere joi, S&P 500 la 9,6% sub record și „Ne înșelăm dacă…”. Al doilea grafic are bare orizontale ordonate, cu șapte nume (au intrat Broadcom și Nvidia), `rows_svg()` în `scripts/build.py`. Limita de cuvinte a urcat de la 400 la 450 (`scripts/render.mjs`); ediția are 446 de cuvinte în română și 449 în engleză.
- **Criteriu de reușită:** editorul nu mai spune că lipsește informația și nici că e prea mult text; niciun fapt nu apare de două ori pe pagină; fiecare fapt nou are rând în `sources.md`.
- **Verificare la ediția următoare:** de făcut. De urmărit în mod special: limita a mai fost coborâtă o dată (de la 850 la 400) pentru „prea mult text”.

### R17. Margini înguste
- **Motiv:** feedbackul editorului (Robert, 13 dec. 2026, în timp ce lucram la R16): „marginile fă-le mai mici ca să ai mai mult spațiu pentru conținut, diferența dintre carduri și partea albă mai mică”.
- **Schimbare:** `template/edition.css`: marginea laterală 9 mm (13 înainte), 6 mm între coloane (8), 4,5 mm sub cardurile de sticlă (8), 5,5 mm deasupra coloanelor (8), cardul negru cu 5 mm de margine interioară (6). Coloanele au 93 mm (88 înainte); `COL_MM` în `scripts/build.py`. Pasul 7 din `WORKFLOW.md`.
- **Criteriu de reușită:** editorul nu mai cere margini mai mici; pagina nu pare înghesuită la tipărire (marginea de 9 mm e peste zona netipăribilă a imprimantelor obișnuite, de circa 5 mm).
- **Verificare la ediția următoare:** de făcut.
- **Neconfirmat:** am înțeles „diferența dintre carduri și partea albă” ca spațiul dintre cardurile de sticlă de sus și pagina albă. Dacă era vorba de spațiul dintre cardul negru și coloana albă, acela a scăzut și el (6 mm).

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
- **Rescrisă în aceeași seară (vezi R11):** de la „cel mult un grafic” la „cel mult două, amândouă în Market Pulse”, pentru că randamentele au trecut din carduri în grafice.
- **Schimbare:** pasul 3 din `WORKFLOW.md`; `bars_svg()` în `scripts/build.py` (la început `chart_svg()`) desenează cinci bare (variația S&P 500 în fiecare zi), cu valoarea pe fiecare, ziua despre care e ediția în portocaliu și o singură notă („Fed majorează dobânda”).
- **Criteriu de reușită:** graficul se înțelege fără legendă și fără textul de lângă el; editorul nu mai cere simplificarea lui.
- **Verificare la ediția următoare:** de făcut.

### R9. Portocaliu neon
- **Motiv:** feedbackul editorului (Robert, 13 dec. 2026, la a treia variantă): „fă portocaliul mai aprins, neon”. La varianta dinainte am păstrat portocaliul platformei, `#F5871E`, și l-am întrebat dacă îl vrea mai aprins.
- **Schimbare:** `--acc` în `template/edition.css` și bara portocalie din `chart_svg()` (`scripts/build.py`) sunt `#FF6A00`; titlul portocaliu și butonul de abonare au o lumină discretă în jur, doar pe fondul negru. Pasul 7 din `WORKFLOW.md`.
- **Criteriu de reușită:** editorul acceptă nuanța; dacă o vrea și pe site sau pe platformă, se schimbă acolo separat (newsletterul e singurul loc cu această valoare).
- **Verificare la ediția următoare:** de făcut.

### R10. Subsolul trimite spre platformă și e mic
- **Motiv:** feedbackul editorului (Robert, 13 dec. 2026): „Nu avem nevoie de footer cu newsletter, că dacă îl primești înseamnă că deja ești abonat; ar trebui să te îndrume spre platformă și să îți zică că acolo se publică indicatorii de monitorizare și rapoartele concrete cu oportunitățile de investiții”, apoi „fă footerul mai mic”.
- **Schimbare:** pasul 7 din `WORKFLOW.md`; subsolul din `template/edition.html.j2` e o propoziție, butonul „Explorează platforma” și nota pe un rând (circa 22 mm în loc de 30).
- **Criteriu de reușită:** editorul nu mai cere schimbarea subsolului; când vor exista cifre, clicurile spre platformă din ediție.
- **Verificare la ediția următoare:** de făcut.

### R11. Cardurile de sticlă poartă temele, randamentele stau în grafice
- **Motiv:** feedbackul editorului (Robert, 13 dec. 2026): cardurile cu randamentul a trei instrumente „nu au designul potrivit”, le vrea „mai transparente, ca un geam lichid”; apoi „în cardurile lichide de sus vreau temele discutate în newsletter, randamentele să reiasă din grafice” și „cardurile de geam lichid transparente”. A trimis ca reper un card de sticlă închisă, cu o lumină colorată pe stânga.
- **Schimbare:** pașii 3 și 7 din `WORKFLOW.md`; cele trei carduri au acum tema, nu o cifră (Decizia Fed, Centrele de date AI, Oracle și Micron) și sunt transparente, cu marginea luminată; propoziția de sub titlu a dispărut, pentru că spunea același lucru. Randamentele sunt în două grafice din „Market Pulse” (R8 a fost rescrisă): pe zile și pe săptămână. Dobânda SUA pe 10 ani și petrolul nu mai apar pe pagină: nu sunt teme ale ediției.
- **Lumina albastră:** la cererea lui, apare și pe cardul negru, de la mijlocul marginii stângi în jos, și continuă în subsol; nimic în colțul din stânga sus al cardului („scoate nuanța din colțul de sus stânga al cardului negru”). Lumina din colțul din dreapta sus a rămas: am înțeles cererea literal, neconfirmat.
- **Criteriu de reușită:** editorul acceptă cardurile și graficele fără altă schimbare de formă; un cititor poate spune din grafice cu cât au scăzut acțiunile și cine a scăzut mai mult.
- **Verificare la ediția următoare:** de făcut.

### R12. Implicația pentru piețe și pentru investitor
- **Motiv:** feedbackul editorului (Robert, 13 dec. 2026): „ce nu ai inclus până acum este să explici implicația pe care o au informațiile pe care tu le-ai expus asupra piețelor financiare și a investitorului”. Ediția spunea ce s-a întâmplat și ce urmează, dar nu ce înseamnă.
- **Schimbare:** pasul 4 din `WORKFLOW.md`; în cardul temei, blocul „Ce înseamnă”, cu două paragrafe („Pentru piețe.”, „Pentru investitor.”).
- **Criteriu de reușită:** editorul nu mai cere implicația; un cititor poate spune, după lectură, ce se schimbă pentru el. Fără nicio formulare care să poată fi citită ca recomandare.
- **Verificare la ediția următoare:** de făcut.

### R13. Cardul temei conține raționamentul, nu prezentarea raportărilor
- **Motiv:** feedbackul editorului (Robert, 13 dec. 2026): „raportarea Oracle și Micron este într-adevăr importantă, dar nu este de pus pe cardul din dreapta. Acolo trebuie să avem un reasoning, cel mai punctual, care susține ideea și graficele prezentate în stânga”.
- **Schimbare:** pașii 2 și 4 din `WORKFLOW.md`; cardul negru are trei argumente cu afirmația în față („Nu dobânzile au speriat piața.”, „A speriat-o o veste despre bani.”, „Nu a căzut tot ce înseamnă AI.”), fiecare cu dovada lui. Fișele Oracle și Micron (28,5 mld. $, 86%), „Ce urmărești” și „Ne înșelăm dacă…” au ieșit din card; ce urmează și ce rezultat ar schimba așteptările stau în cardul de sticlă „Săptămâna aceasta”.
- **Criteriu de reușită:** fiecare argument din card are o cifră din graficele din stânga sau un fapt cu sursă în `sources.md`; editorul nu mai cere mutări între card și restul paginii.
- **Verificare la ediția următoare:** de făcut.

### R14. Loc fix pentru sentimentul investitorilor
- **Motiv:** feedbackul editorului (Robert, 13 dec. 2026): „tot în stânga introdu un spațiu unde vom pune în fiecare săptămână indicatorul de sentiment al investitorilor și sub care vom argumenta legătura dintre partea economică și sentiment (nu ceva ce e evident, ci ceva în plus față de legătura evidentă)”.
- **Schimbare:** pașii 1 și 4 din `WORKFLOW.md`; blocul „Sentimentul investitorilor” din `template/edition.html.j2` (o bară împărțită în trei, cu procentele deasupra, și un paragraf); cifrele vin din `data/sentiment.json`. Indicatorul ales de mine, neconfirmat de editor: sondajul săptămânal AAII, pentru că apare în fiecare săptămână și are sursă publică.
- **Criteriu de reușită:** blocul apare în fiecare ediție, cu cifrele săptămânii; paragraful de sub el spune ceva ce nu reiese din graficele de preț.
- **Verificare la ediția următoare:** de făcut; de confirmat cu editorul indicatorul.

### R15. Titlurile de secțiune fără liniuța portocalie
- **Motiv:** feedbackul editorului (Robert, 13 dec. 2026): „scoate linia verticală mică portocalie din fața titlurilor și introdu altă metodă de afișare a titlului”.
- **Schimbare:** pasul 7 din `WORKFLOW.md`; `.sec` în `template/edition.css` e o capsulă: neagră pe alb, de sticlă pe cardul negru (aceleași două feluri de carduri ale paginii, în mic).
- **Criteriu de reușită:** editorul acceptă forma titlurilor.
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
