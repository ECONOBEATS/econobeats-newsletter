# Ediția din 14 decembrie 2026: surse și note de lucru

**Ora-limită a cercetării:** duminică, 13 decembrie 2026, 18:45 (ora României). Nimic apărut după această oră nu a intrat în ediție.

Cifrele de piață vin din `data/` (descărcate cu `scripts/fetch_data.py`) și sunt calculate de `scripts/week_numbers.py` în `data/numbers.json`. Variațiile săptămânale compară închiderea de vineri, 4 decembrie, cu cea de vineri, 11 decembrie.

## Fapte și surse

| Fapt din ediție | Valoare | Sursă | Verificat |
|---|---|---|---|
| Decizia Fed, 9 dec. (14:00 ET) | +0,25 pp, la 4,00–4,25%, vot 12–0 | comunicatul FOMC, federalreserve.gov | da, citit direct |
| Proiecția mediană pentru finalul lui 2027 | 4,6% (4,1% în septembrie), adică încă două majorări de 0,25 pp | Summary of Economic Projections, federalreserve.gov | da, citit direct |
| Dobânda dedusă din futures pentru decembrie 2027 | 4,60% la 11 dec.; 4,655% la 4 dec. | contractul CME ZQZ27 prin Yahoo Finance; calcul 100 − preț | da, recalculat |
| Probabilitatea unei majorări pe 27 ianuarie | 70–80% | calcul propriu din contractul februarie 2027 (circa 80%); Newsquawk (circa 70%) | interval, sursele diferă |
| Inflația SUA, noiembrie (10 dec., 8:30 ET) | 3,7% anual; de bază 2,9%; −0,1% lunar | comunicatul BLS (cpi.nr0) | da; în linie cu consensul (AP, Dow Jones) |
| Randamentul SUA pe 10 ani | 5,01% → 4,88% (−13 pb); 9 dec.: 4,92%; 10 dec.: 4,93% | Trezoreria SUA, curba randamentelor la paritate | da |
| S&P 500 | 7.297,07 → 7.066,17 (−3,16%); joi −2,91%, a treia cea mai slabă zi din 2026; miercuri +0,01% | Yahoo Finance (^GSPC) | da, recalculat |
| Aproape toate acțiunile au scăzut joi | circa 95% din S&P 500 | AP | sursă secundară |
| Brent | 91,63 → 83,04 $ (−9,37%); vineri −7,92%; cea mai joasă închidere din 5 august | Yahoo Finance (BZ=F) | da, recalculat |
| Motivul scăderii petrolului | speranțe privind încheierea războiului cu Iranul | Reuters, AP | sursă secundară |
| Nscale | pe 9 dec. a anunțat oprirea temporară a lucrărilor la campusul construit pentru Anthropic, până la închiderea finanțării (așteptată în T1 2027) | MetroNews, Bloomberg (9 dec.), TechCrunch (10 dec.) | sursă secundară, trei publicații |
| Nebius, CoreWeave, Vertiv, pe săptămână | −17,1%, −15,0%, −10,1% | Yahoo Finance | da, recalculat |
| Oracle și Micron, pe săptămână (graficul al doilea) | −0,35% (pe grafic −0,4%), +4,08% | Yahoo Finance | da, recalculat |
| Sentimentul investitorilor (AAII), săptămâna încheiată miercuri, 9 dec., publicat 10 dec. | optimiști 41,5%, neutri 22,6%, pesimiști 35,8% | tabelul AAII (aaii.com/sentimentsurvey/sent_results) și articolul „AAII Sentiment Survey: Optimism Lags” | da, citit la sursă; salvat în `data/sentiment.json` |
| Pesimiștii, cu patru săptămâni înainte (11 nov.) | 51,4% | același tabel | da |
| „De circa cinci ori mai mult decât indicele” | Nebius −17,08% și CoreWeave −15,00% față de S&P 500 −3,16%: de 5,4 și de 4,7 ori | calcul din `numbers.json` | da, recalculat |
| A treia cea mai slabă zi din an (joi, −2,91%) | după 5 nov. (−4,36%) și 20 nov. (−3,70%) | `numbers.json`, din închiderile Yahoo Finance | da, recalculat |
| Oracle: investiții în trimestrul încheiat în august | 28,5 mld. $ (8,5 mld. $ cu un an înainte) | comunicatul Oracle pentru T1 fiscal 2027, copie de agenție | nu direct de pe site-ul companiei |
| Oracle: datorii | circa 125 mld. $ | același comunicat (bilanț) | nu direct de pe site-ul companiei |
| Oracle: comenzi semnate (RPO) | 664 mld. $ | același comunicat | nu direct de pe site-ul companiei |
| Oracle: data rezultatelor | luni, 14 dec., după închidere | anunțul companiei | da |
| Micron: estimările pentru trimestru | venituri 61,5 mld. $ ± 1,5; marjă brută circa 86% (trimestrul trecut: 87,0%) | comunicatul Micron, copie de agenție | nu direct de pe site-ul companiei |
| Micron: data rezultatelor | joi, 17 dec., după închidere | anunțul companiei | da |
| Prețul acțiunilor anul acesta | Oracle −50,1%; Micron +165,1% (până la 11 dec.) | Yahoo Finance | da, recalculat |
| BCE, 17 dec. | toți cei 73 de economiști așteaptă +0,25 pp, la 2,75% | sondaj Reuters | sursă secundară |
| Banca Japoniei, 18 dec. | toți cei 70 de economiști așteaptă +0,25 pp, la 1,50% | sondaj Reuters, prin Newsquawk | sursă secundară |
| PPI și vânzările cu amănuntul din SUA | marți și miercuri, 8:30 ET | calendarele BLS și Census | da |

## Ce nu a intrat în ediție

- La a treia variantă (feedbackul editorului, `feedback.md`) au ieșit de pe pagină, deși sunt verificate în tabelul de mai sus: proiecția Fed pentru 2027 și dobânda dedusă din futures, probabilitatea majorării din ianuarie, inflația din noiembrie, Vertiv, comenzile semnate ale Oracle, veniturile estimate de Micron, variațiile de preț din acest an, PPI și vânzările cu amănuntul, STOXX Europe 600, dolarul și aurul.
- „Investitorii se așteptau” (la majorarea Fed) se sprijină pe contractul futures pentru ianuarie: 4,165% dedus pe 4 dec., adică majorarea era aproape complet în preț cu cinci zile înainte. Indicatorul stă aici, nu pe pagină.
- Rezerva despre cauză: pauza Nscale a fost anunțată miercuri, 9 dec.; vânzările au început joi dimineață și au cuprins circa 95% din S&P 500 (AP). Pagina spune ordinea evenimentelor și cine a scăzut mai mult, nu că pauza e singura cauză.
- Ora-limită a cercetării și felul în care s-au calculat variațiile: doar în acest fișier.
- La varianta cu raționamentul în cardul negru au ieșit de pe pagină: investițiile Oracle (28,5 mld. $) și datoriile ei, „Ne înșelăm dacă…”, ora raportărilor. Dobânda SUA pe 10 ani a revenit, ca argument.
- Interpretări, nu fapte: „îndoiala e la banii pentru construcție, nu la cererea de cipuri” (se sprijină pe o singură săptămână; Micron a urcat înainte de propriile rezultate, poate din alte motive) și „dobânzile nu i-au speriat” (din scăderea pesimiștilor în sondajul AAII în săptămânile dinaintea majorării).
- Indicatori de sentiment verificați și nefolosiți: Fear & Greed al CNN (29 pe 10 dec., din presă, nu de la sursă); VIX (20,73 miercuri, 26,23 joi, 23,25 vineri).
- La ultima variantă, cardurile de sus poartă temele ediției, nu cifre: dobânda SUA pe 10 ani (5,01% → 4,88%) și petrolul (Brent −9,37%) nu mai apar pe pagină. A doua cea mai slabă săptămână din an pentru S&P 500 și a treia cea mai slabă zi (joi): verificate, nefolosite.
- Orele deciziilor BCE, Băncii Angliei și Băncii Japoniei: neconfirmate din paginile oficiale; a rămas doar ziua.
- Așteptările pentru Banca Angliei: sursele se contrazic (de la „împărțit egal” la circa 90%); în calendar apare doar decizia.
- Fluxul de numerar liber al Oracle (−5 mld. $ în trimestru): verificat, dar scos la scurtarea textului, ca termen care cerea explicație.
- Aurul și nivelurile de decontare pentru WTI: surse secundare contradictorii.
- Afirmația că marja de 86,25% anunțată de Micron ar fi un prag minim: neconfirmată.

## Temele comparate

| Temă | De ce săptămâna aceasta | Ce așteaptă deja investitorii | Ce ar putea surprinde | Active |
|---|---|---|---|---|
| **A. Finanțarea construcției AI (aleasă)** | Oracle raportează luni, Micron joi; cea mai mare mișcare a săptămânii a fost aici | estimările proprii ale companiilor | tăieri de investiții, comenzi în scădere, marjă sub estimare | acțiunile din infrastructura AI, cipuri, randamente |
| B. BCE: ultima majorare? | decizie joi | +0,25 pp, toți economiștii din sondaj | tonul despre pasul următor | euro, randamente europene |
| C. Banca Japoniei și yenul la 161 | decizie vineri | +0,25 pp, toți economiștii din sondaj | o amânare | yen, randamente japoneze |
| D. Banca Angliei | decizie joi | neclar | orice rezultat | lira |
| E. PPI și vânzările cu amănuntul din SUA | marți și miercuri | o nouă majorare a Fed în ianuarie, 70–80% | date slabe | randamente, dolar |

A a fost aleasă pentru că explică cea mai mare mișcare a săptămânii, rezultatul e cu adevărat incert, iar deciziile băncilor centrale sunt aproape complet anticipate.

## Ce s-a publicat, cuvânt cu cuvânt

De comparat cu ce s-a întâmplat, fără a modifica textul (`WORKFLOW.md`, pasul 8). Aceasta e varianta trimisă editorului pe 13 dec. 2026 seara, după ultimul lui feedback.

### Engleză

- **This week: Oracle and Micron.** They report on Monday and Thursday. If Oracle cuts investment or Micron's profit margin falls below 86%, AI stocks could fall.

**Is there still money for AI data centres?**

- **Rates did not scare the market.** The Fed's rise was expected; stocks did not move on the day. Over the week the US 10-year interest rate fell from 5.01% to 4.88%.
- **News about money did.** Also on Wednesday, Nscale stopped work on a data centre for Anthropic until its financing is in place. Thursday was the third-worst day of the year for stocks.
- **Not everything AI fell.** CoreWeave and Nebius build and rent data centres: they fell 15% and 17%. Micron sells chips: it rose. Our reading: the doubt is about money for building, not about demand for chips.

- **What it means. For markets.** Expected central bank decisions no longer move prices, and Thursday's and Friday's (ECB, Bank of Japan) are expected. News about money for AI moves them.
- **What it means. For investors.** On Thursday about 95% of S&P 500 stocks fell: anyone holding just an index fund lost too. Over the week, CoreWeave and Nebius lost about five times as much as the index. What matters is how much AI you hold.

- **Investor sentiment. Optimism just before the fall.** In four weeks the share of bearish investors fell from 51% to 36%, even though the Fed was about to raise rates: rates did not scare them. Answers were collected until Wednesday; Thursday's fall only shows in this Thursday's reading.

### Română

- **Săptămâna aceasta: Oracle și Micron.** Raportează luni și joi. Dacă Oracle taie investițiile sau marja de profit a Micron scade sub 86%, acțiunile AI pot scădea.

**Mai sunt bani pentru centrele de date AI?**

- **Nu dobânzile au speriat piața.** Majorarea Fed era așteptată; în ziua deciziei, acțiunile nu s-au mișcat. Dobânda SUA pe 10 ani a scăzut pe săptămână de la 5,01% la 4,88%.
- **A speriat-o o veste despre bani.** Tot miercuri, Nscale a oprit un centru de date pentru Anthropic până se asigură finanțarea. Joi a fost a treia cea mai slabă zi a anului pentru acțiuni.
- **Nu a căzut tot ce înseamnă AI.** CoreWeave și Nebius construiesc și închiriază centre de date: au scăzut cu 15% și 17%. Micron vinde cipuri: a urcat. Citim asta așa: îndoiala e la banii pentru construcție, nu la cererea de cipuri.

- **Ce înseamnă. Pentru piețe.** Deciziile așteptate ale băncilor centrale nu mai mișcă prețurile, iar cele de joi și vineri (BCE, Banca Japoniei) sunt așteptate. Le mișcă știrile despre banii pentru AI.
- **Ce înseamnă. Pentru investitor.** Joi au scăzut circa 95% din acțiunile din S&P 500: a pierdut și cine are doar un fond pe indice. Pe săptămână, CoreWeave și Nebius au pierdut de circa cinci ori mai mult decât indicele. Contează cât AI ai în portofoliu.

- **Sentimentul investitorilor. Optimism chiar înaintea căderii.** În patru săptămâni, pesimiștii au scăzut de la 51% la 36%, deși Fed urma să majoreze dobânda: dobânzile nu i-au speriat. Răspunsurile au fost strânse până miercuri; căderea de joi apare abia în cifra de joia aceasta.

Raportările sunt „după închiderea bursei americane” (16:00 la New York, 23:00 în România), fără oră exactă anunțată; pe pagină apare doar ziua.

## Varianta a doua (broșura), nepublicată

Păstrată pentru comparație: avea patru scenarii numerotate, pe care editorul le-a cerut scoase.

### Engleză

**Is Nscale a one-off, or is money for AI data centres getting harder to find?**

1. **As expected.** Both meet their own forecasts and Oracle keeps investing. Then: Nscale looks like a one-off; AI stocks could steady.
2. **Money gets tight.** Oracle cuts investment or its signed orders shrink. Then: fewer orders for chips and equipment; those stocks could fall.
3. **Chip prices turn.** Micron forecasts a margin clearly below 86%. Then: memory prices may have peaked; chip stocks under pressure.
4. **Better than expected.** Oracle's orders grow and Micron forecasts above 87%. Then: financing worries ease; AI stocks could recover.

We are wrong if results match forecasts and these stocks still fall. Then the selling has another cause.

What to watch: Mon 14 Dec, after the US close (about 16:00 New York). Oracle: investment ($28.5bn last quarter) and signed orders ($664bn). Thu 17 Dec, same hour. Micron: margin forecast (about 86%). Investment held and orders growing: as expected. Cuts or shrinking orders: money is getting tight.

### Română

**E Nscale un caz izolat sau banii pentru AI se găsesc tot mai greu?**

1. **Conform așteptărilor.** Ambele își ating estimările; Oracle investește mai departe. Atunci: Nscale pare un caz izolat; acțiunile AI se pot stabiliza.
2. **Finanțare mai grea.** Oracle taie investițiile sau îi scad comenzile. Atunci: comenzi mai mici de cipuri și echipamente; acțiunile lor pot scădea.
3. **Cipuri mai ieftine.** Micron estimează o marjă clar sub 86%. Atunci: prețul memoriei pare să fi atins vârful; presiune pe acțiunile de cipuri.
4. **Peste așteptări.** Comenzile Oracle cresc, iar Micron estimează peste 87%. Atunci: temerile de finanțare scad; acțiunile AI își pot reveni.

Ne înșelăm dacă rezultatele sunt cele estimate, iar aceste acțiuni tot scad. Atunci vânzările au altă cauză.

Ce urmărești: Luni, 14 dec., circa 23:00 (ora României). Oracle: investițiile (28,5 mld. $ trimestrul trecut) și comenzile semnate (664 mld. $). Joi, 17 dec., aceeași oră. Micron: marja estimată (circa 86%). Investiții menținute și comenzi în creștere: conform așteptărilor. Tăieri sau comenzi în scădere: finanțare mai grea.
