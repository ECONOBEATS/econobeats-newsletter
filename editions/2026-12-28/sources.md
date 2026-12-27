# Ediția din 28 decembrie 2026: surse și note de lucru

**Ora-limită a cercetării:** duminică, 27 decembrie 2026, 16:50 (ora României). Nimic apărut după această oră nu a intrat în ediție. Datele de piață au fost descărcate la 16:37.

Cifrele de piață vin din `data/` (descărcate cu `scripts/fetch_data.py`) și sunt calculate de `scripts/week_numbers.py` în `data/numbers.json`. **Săptămâna are patru ședințe:** vineri, 25 decembrie, bursa din New York a fost închisă, așa că variațiile săptămânale compară închiderea de vineri, 18 decembrie, cu cea de joi, 24 decembrie (ședință scurtă, până la 13:00, ora New Yorkului). `week_numbers.py` a fost corectat pentru acest caz (vezi `CHANGELOG.md`).

Numărătoarea temei vine din `scripts/santa_study.py` → `data/santa_study.json`, pe închiderile zilnice ale S&P 500 din 1950 (`data/history/gspc.csv`, Yahoo Finance).

## Fapte și surse

| Fapt din ediție | Valoare | Sursă | Verificat |
|---|---|---|---|
| „S&P 500 a urcat cu 1,8%” | 7.301,33 (18 dec.) → 7.430,93 (24 dec.): +1,78%; luni +0,66%, marți −0,42% (7.318,07), miercuri +0,82%, joi +0,71% | Yahoo Finance (^GSPC), `numbers.json` | da, recalculat |
| „E cu 5,0% sub maximul din octombrie” | −4,96% față de închiderea-record din 6 oct. 2026 (7.818,93) | `numbers.json` | da, recalculat |
| „Marți a scăzut din cauza legii cipurilor” | AP (Stan Choe, 22 dec.): producătorii de cipuri au apăsat pe piață „după ce Camera Reprezentanților a aprobat un proiect menit să țină cele mai avansate cipuri americane și echipamentele de fabricare departe de China”; Nvidia −4,6%, AMD −5,8%, Broadcom −2,7%; „majoritatea acțiunilor din indice au crescut” | AP prin BNN Bloomberg; prețurile din Yahoo Finance | relatare + prețuri: Nvidia −4,60%, S&P 500 −0,42%, fondul de semiconductori SMH −4,74% (cu rezerva zilei de dividend, vezi mai jos) |
| Legea: ce interzice | „Export Controls Modernization Act”; Departamentul Comerțului nu mai poate da licențe de export către companii din China pentru cipurile „restricționate” (între ele, Nvidia Blackwell); pentru cele „acoperite” (Nvidia H200), licență cu 15 zile de preaviz către Congres; vizează și închirierea de cipuri prin cloud și, după NBC, multe echipamente de fabricare | ABC News (21 dec.), NBC News (24 dec.) | două relatări; textul legii necitit |
| „Congresul a votat…” (carduri) | Senatul: duminică, 20 dec., în unanimitate; Camera: luni, 21 dec., 331–0 (101 absenți) | ABC News (21 dec.) | o relatare cu cifra votului; AP și Yahoo confirmă votul Camerei. Cifra votului nu mai e pe pagină |
| „Beijingul amenință cu măsuri de răspuns” | Ministerul de Externe chinez, joi, pe X: legea „dăunează relațiilor bilaterale”, China „va răspunde cu contramăsuri ferme” dacă SUA nu o opresc; Ministerul Comerțului amenințase marți | NBC News (24 dec.), CNBC (23 dec.) | două relatări |
| „Miercuri a recuperat 4,4%, după ce președintele Trump a ezitat să semneze legea” | Nvidia +4,36% miercuri. Trump, marți: „Vom vedea, mă uit la ea acum”; către WSJ: legea „ar putea duce aceste acțiuni în jos foarte substanțial”. CNBC: scepticismul lui a ajutat acțiunile de cipuri; titlul CNBC: „…as Trump weighs AI chip export bill” | ABC News (24 dec.), CNBC (23 dec.), Yahoo Finance | relatări + preț. „A ezitat” e rezumatul nostru |
| „joi a anunțat că o va semna” | Trump către NBC, joi 24 dec.: „Cred că e o lege care poate crea multe probleme, dar o voi semna”, „Nu voi folosi dreptul de veto”; nesemnată la ora relatărilor | NBC News, ABC News (24 dec.) | două relatări. Nu știm dacă a fost semnată între timp |
| „armistițiul comercial cu China, prelungit cu șase luni miercuri, spre închidere” | Bessent și Greer, comunicat comun: „Acordul de la Busan” se prelungește cu șase luni, până la 10 iulie 2027 (expira la 10 ian.); CNBC: acțiunile de cipuri „și-au extins câștigurile în ultimele minute de tranzacționare, după anunț” | NBC News (23 dec., 16:03 ET), CNBC (23 dec., 16:05 ET) | două relatări; pe site-urile Trezoreriei și USTR nu am găsit comunicatul. Confirmarea Chinei: negăsită (ambasada nu a răspuns NBC) |
| „Joi a crescut datorită armistițiului” | joi +0,71%; indicele a deschis direct la 7.421 (+0,57% față de închiderea de miercuri) și a rămas acolo. CNBC (24 dec.): „temerile comerciale s-au domolit”; petrolul a scăzut după ce Trump a exclus un „plan imediat” împotriva Iranului | `intraday.csv` (bare de 30 de minute), CNBC | cauza e a relatărilor, potrivită cu prețurile: saltul e la deschidere, după o știre apărută la închiderea din ajun. **Miercuri**, creșterea (+0,82%) a venit în cea mai mare parte înaintea anunțului (7.363 la 15:00 ET, 7.378 la închidere), de aceea pagina leagă armistițiul de joi, nu de miercuri |
| „au urcat aproape nouă din zece acțiuni” | joi: „aproape nouă din zece acțiuni din S&P 500”, toate cele 11 sectoare pe plus | investingLive, CNBC (24 dec.) | sursă secundară; necalculat de noi (nu avem prețurile celor 500 de acțiuni) |
| „Inflația fără alimente și energie: 3,4% în noiembrie” | indicele PCE fără alimente și energie: +3,4% anual (oct. +3,3%, sept. +3,2%); total +3,8% (oct. +3,9%); publicat miercuri, 23 dec. | BEA (bea.gov), citit direct | da |
| „peste estimări” | estimarea: 3,3% (fără alimente și energie), 3,7% (total); „cea mai mare din noiembrie 2023” (Kevin Gordon, Schwab) | Yahoo Finance (23 dec.) | consens: sursă secundară. Ediția din 21 dec. scria aceeași estimare, 3,3% |
| „Economia SUA a crescut în ritm anual de 4,3% în trimestrul trei” | PIB real T3 2026: +4,3% anualizat, a treia estimare (T2: +2,2%) | BEA, citit direct | da |
| „Inflația peste estimări, care îl împinge pe Fed să scumpească creditul” | mecanismul, spus o dată (R27). Fed a ridicat dobânda la 4,00–4,25% pe 9 dec. (12–0) | comunicatul Fed din 9 dec., federalreserve.gov | da |
| „piața îi dădea 84% șanse acum o săptămână și 86% azi” | probabilitatea unei majorări de 0,25 pp pe 27 ian. 2027, dedusă din contractul futures pe dobânda Fed ZQG27 (4,355 față de EFFR 4,14); 84% la 18 dec. | `numbers.json`, `facts.fed_next_meeting` (Yahoo Finance, Fed New York) | da, calculul nostru. CME FedWatch: 82,7% la 23 dec. (Yahoo), metodă ușor diferită |
| „Credem că investitorii se așteptau deja la o nouă majorare” | judecata noastră: probabilitatea a urcat doar de la 84% la 86%, randamentul la 10 ani de la 5,02% la 5,03% în ziua cifrei | `numbers.json`, Trezoreria SUA | interpretare, anunțată cu „Credem că” |
| „Miercuri apare procesul-verbal al ședinței Fed din decembrie” | Fed publică procesul-verbal la trei săptămâni după decizie (9 dec. → 30 dec.); calendarele dau miercuri, 30 dec., 14:00 ET | regula din calendarul Fed (federalreserve.gov); Investrade, LiteFinance | ziua: dedusă din regulă și confirmată de două calendare; ora nu e pe pagină (R5) |
| „Joi: cererile de șomaj, estimate la 185.000” | cereri inițiale, săptămâna până la 26 dec.; estimare 185.000, anterior 181.000 | calendare (Investrade, LiteFinance) | sursă secundară; dol.gov a refuzat accesul (403) |
| „Vineri, bursa e închisă” | 1 ianuarie 2027, Anul Nou; joi, 31 dec., ședință întreagă la acțiuni, obligațiunile se închid la 14:00 ET | nyse.com, sifma.org | da, citit direct |
| Indicele de sentiment: 67/100, „Optimism” | 67,1 la 24 dec.; grupele: prețuri 58,2, opțiuni 64,5, cuvinte 78,5 | `data/sentiment_index.json` (`scripts/sentiment_index.py`) | da, calculul nostru |
| „VIX… a coborât la 14,8” | 14,82 la 24 dec., −14,8% pe săptămână | Cboe prin Yahoo Finance | da |
| „în sondajul AAII de miercuri optimiștii i-au depășit pe pesimiști” | săptămâna până la 23 dec.: optimiști 41,5%, neutri 25,4%, pesimiști 33,2% (cu o săptămână înainte: 39,2 / 20,6 / 40,2) | aaii.com, pagina de rezultate, citită pe 27 dec. | da |
| „S&P 500 e însă cu 1,5% sub media ultimelor șase luni” | −1,51% față de media închiderilor din ultimele 125 de ședințe | `sentiment_index.json`, `inputs` | da, recalculat |
| „După zilele cu optimism, bursa era mai sus peste o lună în 68% din cazuri, cam cât de obicei (66%)” | după zilele cu indicele în zona „optimism”, din dec. 2005: mai sus după 21 de ședințe în 68% din cazuri (toate zilele: 66%); câștig median 1,3% față de 1,4% | `sentiment_index.json`, `analysis.after_each_state` | da, calculul nostru. Pozițiile administratorilor de active (CFTC) sunt din raportul de la 21 dec. |

## Tema: „Ce spune raliul de Moș Crăciun despre 2027?”

Definițiile au fost fixate înainte de a ne uita la rezultate (sunt în capul scriptului):

- **Fereastra** = ultimele cinci ședințe din decembrie și primele două din ianuarie (definiția din Stock Trader's Almanac); randamentul ei = închiderea celei de-a șaptea ședințe față de închiderea dinaintea primei.
- **Fereastră ratată** = randament sub zero.
- **Ce a urmat** = anul calendaristic în care se încheie fereastra (ultima închidere a anului față de ultima închidere a anului dinainte) și cele 63 de ședințe de după fereastră.
- **Reperul** = orice șir de șapte ședințe din 1950 încoace.

| Fapt din ediție | Valoare | Verificat |
|---|---|---|
| „a urcat în 58 din 76 de astfel de ferestre” | 76 de ferestre încheiate, 1950/51–2025/26; 58 pe plus (76%), 18 pe minus | calculul nostru; Carson (Ryan Detrick, prin CNBC): 76,3% |
| „cu un câștig mediu de 1,25%” | media tuturor celor 76: 1,25%; mediana 1,21% | calculul nostru; CNBC: „peste 1%” din 1950; Admirals: 1,3% |
| „față de 0,25% în șapte ședințe oarecare” | 19.361 de șiruri de șapte ședințe din 1950: medie 0,25%, 58% pe plus | calculul nostru |
| „După 17 ferestre ratate, anul s-a încheiat pe plus de 12 ori” | 17 ferestre ratate cu anul încheiat (a 18-a, 2025/26, are anul 2026 încă deschis: +8,6% până la 24 dec.); 12 ani pe plus | calculul nostru |
| „după cele reușite, de 43 de ori din 58” | 43 din 58 (74%), față de 12 din 17 (71%) | calculul nostru |
| „Ultimele trei ferestre au fost pe minus” | 2023/24: −0,88%; 2024/25: −0,53%; 2025/26: −0,11%. Cea mai lungă serie din 1950 (nu mai e pe pagină) | calculul nostru; CNBC dă −0,9%, −0,5%, −0,1% |
| „bursa a urcat cu 23,3% în 2024 și cu 16,4% în 2025” | S&P 500, fără dividende: +23,31% și +16,39% | calculul nostru |
| „fereastra a fost ratată înainte de 2000 și de 2008… a pierdut 10,1% și 38,5%” | fereastra 1999/00: −4,04%, anul 2000: −10,14%; fereastra 2007/08: −2,51%, anul 2008: −38,49% | calculul nostru |
| „După o fereastră ratată, anul a adus în medie 6,7%, față de 10,2% după una reușită” | medii: 6,7% (17 ani) și 10,2% (58 de ani); mediane: 7,1% și 12,6% | calculul nostru |
| „scăderile de peste 10% au venit cam la fel de des după ferestrele reușite (9 din 58) ca după cele ratate (3 din 17)” | ani încheiați cu −10% sau mai rău: 9 din 58 (15,5%) și 3 din 17 (17,6%: 1969, 2000, 2008) | calculul nostru |
| „a urcat în trei cazuri din patru și a început cu +0,7%” | 76%; prima ședință a ferestrei de acum, joi 24 dec.: +0,71% | calculul nostru |
| „Ne înșelăm dacă pe 5 ianuarie S&P 500 închide sub 7.378” | 7.378,44 = închiderea de miercuri, 23 dec., dinaintea ferestrei; fereastra: 24, 28, 29, 30, 31 dec. și 4, 5 ian. (1 ian. bursa e închisă) | `santa_study.json`, `current`; calendarul NYSE |
| „în ultimele zece ferestre, câștigul mediu a fost de 0,48%, sub jumătate din media de după 1950” | ferestrele 2016/17–2025/26: medie 0,48%, 7 pe plus; 0,48 < 1,25 / 2 | calculul nostru |

**Limitele numărătorii.**

- 17 și 18 cazuri sunt puține: diferența dintre 71% și 74% de ani pe plus nu înseamnă nimic, iar diferența dintre mediile de 6,7% și 10,2% vine în bună parte dintr-un singur an (2008). Fără 2008, media de după ferestrele ratate e 9,5%.
- Indicele e fără dividende; înainte de 1957 avea 90 de companii.
- „Fereastra reușită” e definită cu ≥ 0; nicio fereastră nu a fost exact zero.
- Poziția „Credem că fereastra se încheie pe plus” se sprijină pe frecvența de bază (76%) și pe avansul de 0,7% din prima zi, nu pe o analiză a săptămânii care vine. Când prima ședință a fost pe plus, fereastra s-a încheiat pe plus în 37 din 48 de cazuri (77%), adică la fel ca de obicei: prima zi nu prezice restul, doar îi dă un avans. Nu am scris asta pe pagină ca argument.
- **Subgrupuri numărate și nefolosite:** cele 63 de ședințe de după fereastră (după ferestre ratate: pe plus în 9 din 18 cazuri, mediană +0,7%; după cele reușite: 36 din 58, mediană +2,0%). E argumentul cel mai bun al pesimiștilor și a fost pe pagină într-o variantă, dar a ieșit la tăierea pentru spațiu; rămâne aici. Seria de trei ferestre ratate la rând e cea mai lungă din 1950 (CNBC spune „din 1969”, pe altă definiție sau altă serie).

## Interpretările noastre (nu sunt fapte)

- „Credem că investitorii se așteptau deja la o nouă majorare.”
- „Credem că fereastra de acum se încheie pe plus… Nu citim însă în ea anul 2027.”
- „Riscul e răspunsul Chinei la legea cipurilor.”
- „Optimismul s-a întors înaintea prețurilor” (grupa „cuvinte” a indicelui e la 78,5, grupa „prețuri” la 58,2; o distanță atât de mare apare în circa o cincime din zile).

## Ce nu a intrat în ediție

- **S&P Global a coborât ratingul Nvidia** la AA- de la AA, cu perspectivă negativă (Yahoo Finance, 22 dec.). O singură relatare; a doua sursă și comunicatul nu au fost găsite. Nu e pe pagină.
- **Încrederea consumatorilor** (Conference Board, 22 dec.): 92,2 de la 102,4. Citit la sursă; n-a avut loc.
- **Petrolul:** Brent 87,94 USD, −2,3% pe săptămână (marți +3,6%, la 93,90; apoi −3,5% și −3,0%, după ce Trump a exclus un „plan imediat” împotriva Iranului).
- **Randamentele:** 10 ani 5,04% (+6 pb; zilnic 4,98; 5,02; 5,02; 5,03; 5,04), 2 ani 4,85%, 30 de ani 5,43%. Ediția trecută și exemplul de Market Update au fost despre dobânzi; aici doar mecanismul, o dată.
- **Sectoarele și fondurile:** prețurile fondurilor sectoriale din săptămâna dividendelor de sfârșit de trimestru nu se scriu fără a doua sursă (lecția din R35). SMH −4,7% pe săptămână, XLK −0,4%: nefolosite.
- **Anthropic** (+9–11% miercuri, după −11% luni–marți; 303 milioane de acțiuni devin vandabile pe 5 ian.), **vânzările de case noi** (562.000, minimul ultimilor patru ani), **Dow peste 50.000**: o singură sursă fiecare sau fără legătură cu tema.
- **Votul 331–0** și faptul că legea acoperă și echipamentele de fabricare: verificate (ABC, NBC), tăiate pentru spațiu.
- **Calendarul:** luni balanța comercială cu bunuri, marți Case-Shiller, miercuri PMI Chicago, joi PMI China; ISM industrial marți, 5 ian. LiteFinance trece încrederea consumatorilor pe 29 dec.: greșit, a apărut pe 22 dec.

## Newslettere și previzualizări citite ca listă de control (R16)

Admirals, „Can Santa Beat the Chip Bill?” (25 dec.); Vanderbilt Report, săptămâna care vine (27 dec.); calendarul săptămânal Investrade; calendarul LiteFinance; calendarul Finwire prin The Globe and Mail. Din ele au venit: fereastra de Moș Crăciun ca subiect al săptămânii, termenul de semnare a legii (1 ian., o singură sursă, nefolosit), estimarea pentru cererile de șomaj.

## Temele comparate

1. **Raliul de Moș Crăciun și anul următor** (aleasă): idee contestată, verificabilă pe istoric cu scriptul nostru, alta decât tezele din 14 dec. (banii pentru centrele de date AI) și 21 dec. (a fost marți minimul?); are prag și termen (5 ian.).
2. **Poate urca bursa fără producătorii de cipuri?** (marți indicele a pierdut 0,4% cu Nvidia la −4,6%; joi au urcat nouă din zece acțiuni). Ar fi a treia ediție despre AI.
3. **Inflație peste estimări și bursa urcă: mai contează dobânzile?** Aceeași teză ca pe 21 dec.
4. **Legea cipurilor: cât pierde Nvidia din China?** Nu am putut verifica ponderea Chinei în veniturile Nvidia din raportul companiei.

**Teme controversate nefolosite, pentru edițiile următoare (R26):** „primele cinci zile din ianuarie prezic anul” (aceeași familie, de numărat cu același script pe 4–8 ian.); „un an cu o scădere de 12% care se încheie pe plus e urmat de un an bun”; „piața urcă atunci când Fed majorează, pentru că economia e puternică”.

## Ce s-a întâmplat cu condiția și cu consensul din ediția trecută

Ediția din 21 dec.: „Credem că minimul de marți rezistă… Riscul e inflația de miercuri: o cifră peste estimări ar ridica dobânzile. Ne înșelăm dacă S&P 500 închide sub 6.893 în următoarele trei luni.”

- **Consensul scris atunci:** inflația fără alimente și energie „estimată la 3,3%, ca în octombrie”. **Rezultatul:** 3,4%, peste estimare.
- **Riscul numit:** s-a produs cifra, dar nu și urmarea. Randamentul la 10 ani a urcat de la 5,02% la 5,03% în ziua cifrei și la 5,04% joi; probabilitatea majorării din ianuarie, de la 84% la 86%. Bursa a urcat cu 0,8% în acea zi. Am supraestimat cât ar conta o zecime de punct peste estimări când majorarea era deja în prețuri.
- **Condiția:** neatinsă până acum. Cea mai joasă închidere a săptămânii: 7.318,07 (22 dec.), cu 6,2% peste 6.893. Termenul curge până pe 23 martie 2027.
- Exemplul de Market Update din 22 dec. (netrimis) avea pragul „sub 7.121 până la ediția de luni”: neatins.

## Ce s-a publicat, cuvânt cu cuvânt

De comparat cu ce se întâmplă, fără a modifica textul (`WORKFLOW.md`, pasul 8). Text extras din PDF-urile livrate pe 27 dec. 2026.

### Română

```
Market Pulse
S&P 500 a urcat cu 1,8%. E cu
5,0% sub maximul din octombrie.
iul. aug. sept. oct. nov. dec.
Maxim 7.819
7.431
Sursa: Yahoo Finance.
Marți a scăzut din cauza legii cipurilor: Nvidia a pierdut
4,6%. Miercuri a recuperat 4,4%, după ce președintele Trump
a ezitat să semneze legea; joi a anunțat că o va semna.
Joi a crescut datorită armistițiului comercial cu China,
prelungit cu șase luni miercuri, spre închidere: au urcat
aproape nouă din zece acțiuni. Inﬂația peste estimări, care îl
împinge pe Fed să scumpească creditul, n-a oprit creșterea.
Credem că investitorii se așteptau deja la o nouă majorare:
piața îi dădea 84% șanse acum o săptămână și 86% azi.
EconoBeats Sentiment Index
67/100 Optimism
Teamă Prudență Optimism Euforie
Sursa: EconoBeats.
Optimismul s-a întors înaintea prețurilor. VIX, prețul
protecției împotriva scăderilor, a coborât la 14,8, iar în
sondajul AAII de miercuri optimiștii i-au depășit pe pesimiști.
S&P 500 e însă cu 1,5% sub media ultimelor șase luni. După
zilele cu optimism, bursa era mai sus peste o lună în 68%
din cazuri, cam cât de obicei (66%).
Market Outlook · Luni, 28 decembrie 2026
Legea cipurilor a lovit Nvidia. Armistițiul a ridicat bursa.Armistițiul a ridicat bursa.
Legea cipurilor
Congresul a votat interzicerea
vânzării celor mai puternice cipuri
în China. Beijingul amenință cu
măsuri de răspuns.
Inﬂație și creștere
Inﬂația fără alimente și energie:
3,4% în noiembrie, peste estimări.
Economia SUA a crescut în ritm
anual de 4,3% în trimestrul trei.
Sfârșit de an
Miercuri apare procesul-verbal al
ședinței Fed din decembrie. Joi:
cererile de șomaj, estimate la
185.000. Vineri, bursa e închisă.
Theme of the Week
Ce spune raliul de Moș
Crăciun despre 2027?
Se spune că bursa urcă în ultimele cinci ședințe din
an și în primele două din ianuarie, iar când nu urcă,
urmează un an slab. Din 1950, S&P 500 a urcat în 58
din 76 de astfel de ferestre, cu un câștig mediu de
1,25%, față de 0,25% în șapte ședințe oarecare.
Bulls vs Bears
Optimiștii: de obicei, n-a urmat nimic rău. După 17
ferestre ratate, anul s-a încheiat pe plus de 12 ori;
după cele reușite, de 43 de ori din 58. Ultimele trei
ferestre au fost pe minus, iar bursa a urcat cu 23,3%
în 2024 și cu 16,4% în 2025.
Pesimiștii: fereastra a fost ratată înainte de
2000 și de 2008. Indicele a pierdut atunci 10,1% și
38,5%. După o fereastră ratată, anul a adus în medie
6,7%, față de 10,2% după una reușită.
Ce înseamnă
Pentru piețe. Credem că fereastra de acum se
încheie pe plus: a urcat în trei cazuri din patru și a
început cu +0,7%. Nu citim însă în ea anul 2027:
scăderile de peste 10% au venit cam la fel de des
după ferestrele reușite (9 din 58) ca după cele ratate
(3 din 17). Riscul e răspunsul Chinei la legea cipurilor.
Ne înșelăm dacă pe 5 ianuarie S&P 500 închide sub
7.378, nivelul de dinaintea ferestrei.
Pentru investitor. Un obicei al bursei nu e o regulă: în
ultimele zece ferestre, câștigul mediu a fost de
0,48%, sub jumătate din media de după 1950.
Pe platforma EconoBeats publicăm indicatorii de monitorizare și rapoartele concrete cu
oportunități de investiții. www.econobeats.com Explorează platforma
Prețuri la 24 decembrie 2026. Surse: Fed, BEA, Yahoo Finance, Cboe, CFTC, AAII, AP, CNBC, NBC, ABC. Nu este consultanță de investiții.
```

### Engleză

```
Market Pulse
The S&P 500 rose 1.8%. It is 5.0%
below its October high.
Jul Aug Sep Oct Nov Dec
High 7,819
7,431
Source: Yahoo Finance.
On Tuesday it fell because of the chip bill: Nvidia lost 4.6%.
It won back 4.4% on Wednesday, after President Trump
hesitated to sign the bill; on Thursday he said he would.
On Thursday it rose because of the trade truce with China,
extended by six months late on Wednesday: nearly nine in
ten stocks went up. Inﬂation above estimates, which pushes
the Fed to make credit dearer, did not stop the rise. We
think investors already expected another hike: the market
put the chance at 84% a week ago and at 86% today.
EconoBeats Sentiment Index
67/100 Optimism
Fear Caution Optimism Euphoria
Source: EconoBeats.
Optimism came back before prices did. The VIX, the price
of protection against falls, dropped to 14.8, and in
Wednesday's AAII survey bulls outnumbered bears. Yet the
S&P 500 is 1.5% below its six-month average. After days of
optimism the market was higher a month later 68% of the
time, about as often as usual (66%).
Market Outlook · Monday, 28 December 2026
The chip bill hit Nvidia. The truce lifted the market.The truce lifted the market.
The chip bill
Congress voted to ban sales of
the most powerful chips to China.
Beijing is threatening
countermeasures.
Inﬂation and growth
Prices excluding food and energy
rose 3.4% in a year, above
estimates. The US economy grew
at a 4.3% annual rate in Q3.
Year-end
Wednesday: the Fed's December
minutes. Thursday: jobless claims,
estimated at 185,000. Friday: the
exchange is closed.
Theme of the Week
What does the Santa Claus
rally say about 2027?
The saying goes that stocks rise in the last ﬁve
sessions of the year and the ﬁrst two of January,
and that when they do not, a weak year follows.
Since 1950 the S&P 500 has risen in 58 of 76 such
windows, with an average gain of 1.25%, against
0.25% in any seven sessions.
Bulls vs Bears
Bulls: usually nothing bad followed. After 17
failed windows the year ended higher 12 times; after
the ones that rose, 43 times out of 58. The last three
windows ended lower, and the market rose 23.3% in
2024 and 16.4% in 2025.
Bears: the window failed before 2000 and
before 2008. The index lost 10.1% and 38.5% in
those years. After a failed window the year brought
6.7% on average, against 10.2% after one that rose.
What it means
For markets. We think this window ends higher:
three in four have, and it opened with +0.7%. We do
not read 2027 into it: falls of over 10% came about as
often after windows that rose (9 of 58) as after failed
ones (3 of 17). The risk is China's answer to the chip
bill. We are wrong if on 5 January the S&P 500
closes below 7,378, its level before the window.
For investors. A habit of the market is not a rule: in
the last ten windows the average gain was 0.48%,
less than half the average since 1950.
On the EconoBeats platform we publish the monitoring indicators and the reports on
speciﬁc investment opportunities. www.econobeats.com Explore the platform
Prices to 24 December 2026. Sources: Fed, BEA, Yahoo Finance, Cboe, CFTC, AAII, AP, CNBC, NBC, ABC. Not investment advice.
```
