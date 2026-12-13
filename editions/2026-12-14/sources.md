# Ediția din 14 decembrie 2026: surse și note de lucru

**Ora-limită a cercetării:** duminică, 13 decembrie 2026, 18:45 (ora României). Nimic apărut după această oră nu a intrat în ediție. La varianta cu informație nouă (R16) a urmat o a doua rundă, încheiată în aceeași zi la 20:24; a adus doar fapte despre săptămâna 7–11 decembrie și așteptările pentru 14–18 decembrie, publicate până atunci.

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
| Nscale: bani de strâns | cel puțin 30 mld. $, datorie și capital, ca să termine campusul Monarch (Mason County, Virginia de Vest) | Bloomberg, din documentele de listare ale Nscale, citit prin The Next Web și investingLive (10 dec.) | sursă secundară, două publicații care citează aceeași sursă |
| Nscale: garanțiile Nvidia | Nscale negociază cu Nvidia (investitor în Nscale) garanții pentru un împrumut-punte; discuțiile durează mai mult decât se aștepta și nu au dus la un acord | Bloomberg, prin The Next Web; investingLive („remains unresolved”) | sursă secundară |
| Nscale: contractul Anthropic | circa 44,6 mld. $ pe șase ani („circa 45” pe pagină); Anthropic îl poate încheia dacă Nscale nu obține finanțarea (investingLive) sau nu livrează la timp puterea de calcul (The Next Web, după Bloomberg) | investingLive, The Next Web, TechCrunch („up to $45 billion”) | sursă secundară, trei publicații; condiția diferă ușor între ele, pe pagină: „dacă Nscale nu livrează” |
| Broadcom: rezultate, miercuri 9 dec., după închidere | vânzări de cipuri AI +245%, la 22,3 mld. $ („de peste trei ori”); estimarea vânzărilor AI pentru anul fiscal 2027 ridicată de la 115 la 125 mld. $ | SiliconANGLE, Stocktwits, investingLive (9 dec.) | sursă secundară, trei publicații; nu comunicatul companiei |
| Broadcom, Nvidia, pe săptămână | +10,6% (joi +2,0%, vineri +8,7%); −8,1% (joi −5,5%) | Yahoo Finance | da, recalculat; Cboe și Beinsure dau aceeași cifră pentru Nvidia joi |
| Joi au scăzut toate cele 11 sectoare din S&P 500 | de la −1,6% (bunuri de bază, energie, comunicații) la −4,2% (tehnologie) | Cboe Insights (10 dec.); verificat pe fondurile sectoriale XL* din `numbers.json` | da, recalculat |
| S&P 500 față de record | 9,6% sub închiderea-record din 6 oct. 2026 (7.818,93) | `numbers.json` | da, recalculat |
| Dobânda SUA pe 10 ani în ziua deciziei Fed | 5,01% (marți) → 4,92% (miercuri) | Trezoreria SUA | da |
| VIX | 20,7 (miercuri) → 26,2 (joi) | Yahoo Finance (^VIX) | da |
| S&P 500, graficul seriei de timp (portocaliu: săptămâna 7–11 dec.; de la R23 legenda de sub grafic spune doar sursa) | închiderile zilnice din 11 iunie până în 11 decembrie 2026; maximul perioadei: 7.818,93 (6 oct.), care e și închiderea-record; ultima închidere: 7.066,17 | Yahoo Finance (^GSPC), `data/daily.csv` | da |
| Optimiștii față de media istorică | 41,5% față de 37,5% | tabelul AAII | da |
| Oracle: consensul pentru trimestru | venituri circa 21,3 mld. $ (+32–33%) | Earnings Whispers prin Finviz (21,31); TipRanks prin Que (21,32); Financial Modeling Prep (21,30) | consens, trei surse secundare |
| Oracle: bani după investiții, trimestrul trecut | −5 mld. $ (investiții de circa 28 mld. $) | comunicatul Oracle (copie de agenție), Earnings Whispers | da, două surse; pe pagină: „a investit cu 5 miliarde de dolari mai mult decât i-a adus activitatea” |
| Micron: consensul pentru trimestru | venituri circa 61,8 mld. $ (estimarea companiei: 61,5 ± 1,5) | Benzinga (61,81), Chip Dispatch și MarketBeat (61,83) | consens, trei surse secundare |
| Mișcarea dedusă din opțiuni după rapoarte | Oracle: circa 14%; Micron: 13,54% (media pe zece ani: 7,3%) | Que (11 dec.); Chip Dispatch (13 dec.) | câte o singură sursă secundară; pe pagină „circa 14%” |
| S&P 500, căderea din noiembrie: cauza relatată | 5 nov.: −4,4%, cea mai slabă zi din aprilie 2025, „condusă de acțiunile legate de construcția centrelor de date AI”, de teamă că împrumuturile scumpe o încetinesc (AP); 20 nov.: −3,7%, a șaptea ședință de scădere la rând, „temeri că valorile mari și cheltuielile mari ale companiilor AI nu se justifică” (NPR) | AP prin KPTV (5 nov.), NPR prin STLPR (20 nov.), Reuters prin Fortune (20 nov.) | sursă secundară, trei publicații. Alte cauze relatate, care nu sunt pe pagină: rezultatul alegerilor din SUA și discuția despre o bulă (AP), plecarea lui Jensen Huang de la Nvidia (Reuters prin Fortune); 24/7 Wall St: „nicio cauză unică nu explică luna” |
| S&P 500, minimul de după maxim | 6.910,39 pe 20 nov. 2026, cu 11,6% sub închiderea din 6 oct. (7.818,93); ziua de 5 nov.: −4,36% în datele noastre | Yahoo Finance (^GSPC), `data/daily.csv`; NPR dă aceeași închidere și „11,6% sub record” | da, recalculat (`{spx_trough_abs}`) |
| „Aceeași teamă, a doua oară: banii pentru construcția AI” (până la R22: „De două ori, același motiv…”, sub eticheta „Lectura noastră”) | legătura dintre căderea din noiembrie și cea de joi | lectura noastră, anunțată ca atare pe pagină | interpretare, nu fapt relatat |
| Nvidia: avertismentul din raportul trimestrial | partenerii ei care închiriază putere de calcul („neocloud”) „have experienced, and may continue to experience, delays or changes in planned capital raising”; pe pagină: „partenerii ei care construiesc centre de date «au avut și pot avea în continuare întârzieri» la strângerea de capital” | TechCrunch (10 dec.), care citează raportul | sursă secundară, o publicație; raportul Nvidia nu a fost citit direct |
| Broadcom, Nvidia, CoreWeave, Nebius, pe săptămână | +11%, −8%, −15%, −17% (rotunjite; fără graficul pe companii, cifrele stau în al treilea argument) | Yahoo Finance, `numbers.json` | da, recalculat |
| Indicele de sentiment EconoBeats (versiunea 2), la închiderea din 11 dec. 2026 | 33,0 din 100, „prudență”. Cele trei grupe: prețuri 7,8; opțiuni 29,7; poziții și sondaje 61,7. Sub această citire sau la ea: 19,6% din zilele de după 2005. (Versiunea 1, doar cinci măsuri de preț, pe trei ani, arăta 4,9; nu mai e folosită.) | calcul propriu, `scripts/sentiment_index.py`, din `data/sentiment/prices.csv` (Yahoo Finance), `cftc.csv` (CFTC, Traders in Financial Futures) și `aaii.csv` (tabelul AAII, 1987–2026) → `data/sentiment_index.json` | da, recalculat; metoda e a noastră, neauditată de editor |
| Indicele de sentiment: cele nouă măsuri, 11 dec. (scorul = locul în ultimii ei cinci ani, 0–100) | prețuri: S&P 500 cu 6,53% sub media pe 125 de zile (7,1); 3 din 11 fonduri sectoriale peste media pe 50 de zile (18,7); S&P 500 minus TLT pe 20 de zile -9,93 pp (1,2); HYG minus IEF -2,63 pp (4,0). Opțiuni: VIX 23,25 (19,8); VIX / VIX3M 0,96 (17,9); SKEW 140,92 (51,3). Poziții și sondaje: administratorii de fonduri, net lung 43,1% din pozițiile deschise pe contractele E-mini S&P 500, raportul din 2026-12-08 (57,5); AAII optimiști minus pesimiști 5,7 pp, publicat 2026-12-10 (65,9) | Yahoo Finance (^GSPC, ^VIX, ^VIX3M, ^SKEW, TLT, IEF, HYG, XL*), CFTC, AAII; `data/sentiment_index.json` | da, recalculat |
| „Marți, administratorii de fonduri pariau pe creștere cât de obicei” | poziția netă lungă a administratorilor de active la 8 dec.: 43,1% din pozițiile deschise, la percentila 57,5 a ultimilor cinci ani (puțin peste mijloc); la 1 dec.: 44,5% | CFTC, raportul din 8 dec., publicat vineri 11 dec. | da, sursă primară |
| „O asemenea distanță a apărut în circa 1% din zilele de după 2006” | diferența dintre grupa „poziții și sondaje” și grupa „prețuri”: 53,9 puncte; la fel de mare sau mai mare în 1,1% din cele 5273 de zile ale istoricului (din 2005-12-27) | `data/sentiment_index.json`, `analysis.words_minus_prices` | da, recalculat |
| „În 17 din 18 cazuri s-a micșorat într-o lună: de 10 ori au revenit prețurile, de 7 ori a cedat optimismul” | episoade cu diferența de cel puțin 50 de puncte, la minimum 63 de zile de tranzacționare unul de altul: 19, cu cel de acum; pentru 18 se știe ce a urmat. După 21 de zile de tranzacționare diferența era mai mică în 17; în 10 a contat mai mult urcarea grupei „prețuri” decât scăderea grupei „poziții și sondaje”. S&P 500 era mai sus după 63 de zile în 12 din 18 (în toate zilele: 71%). Excepția: 27 ian. 2020 | la fel; lista episoadelor e în fișier | da, recalculat. Eșantion mic; nu e o prognoză |
| Ce spune istoricul indicelui (nu e pe pagină) | nu arată direcția: corelația de rang cu randamentul S&P 500 pe următoarele 63 de zile e -0,05; după zile de „teamă” indicele era mai sus peste trei luni în 66% din cazuri, după zile de „optimism” în 73%. Arată cât de agitată e luna următoare: corelația de rang cu volatilitatea următoarelor 21 de zile e -0,41; volatilitatea mediană anualizată: 22,5% după „teamă”, 14,4% după „prudență”, 11,0% după „optimism”. Variația săptămânală a indicelui merge cu a S&P 500 (R² 0,32) | `data/sentiment_index.json`, `analysis` | da, recalculat |

## Ce nu a intrat în ediție

- La a treia variantă (feedbackul editorului, `feedback.md`) au ieșit de pe pagină, deși sunt verificate în tabelul de mai sus: proiecția Fed pentru 2027 și dobânda dedusă din futures, probabilitatea majorării din ianuarie, inflația din noiembrie, Vertiv, comenzile semnate ale Oracle, veniturile estimate de Micron, variațiile de preț din acest an, PPI și vânzările cu amănuntul, STOXX Europe 600, dolarul și aurul.
- „Investitorii se așteptau” (la majorarea Fed) se sprijină pe contractul futures pentru ianuarie: 4,165% dedus pe 4 dec., adică majorarea era aproape complet în preț cu cinci zile înainte. Indicatorul stă aici, nu pe pagină.
- Rezerva despre cauză: pauza Nscale a fost anunțată miercuri, 9 dec.; vânzările au început joi dimineață și au cuprins circa 95% din S&P 500 (AP). Pagina spune ordinea evenimentelor și cine a scăzut mai mult, nu că pauza e singura cauză.
- Ora-limită a cercetării și felul în care s-au calculat variațiile: doar în acest fișier.
- La varianta cu raționamentul în cardul negru au ieșit de pe pagină: investițiile Oracle (28,5 mld. $) și datoriile ei, „Ne înșelăm dacă…”, ora raportărilor. Dobânda SUA pe 10 ani a revenit, ca argument.
- Interpretări, nu fapte: „îndoiala e la cine plătește construcția, nu la cerere” (se sprijină pe o singură săptămână; Broadcom a urcat după propriile rezultate, Micron înainte de ale ei, poate din alte motive; Oracle, care construiește pe datorie, abia s-a mișcat, după −50% anul acesta; Nvidia vinde cipuri și a scăzut), „Dacă reduce investițiile, îndoiala ajunge la vânzătorii de cipuri” și „dobânzile nu i-au speriat” (din scăderea pesimiștilor în sondajul AAII în săptămânile dinaintea majorării).
- Indicatori de sentiment verificați și nefolosiți: Fear & Greed al CNN (29 pe 10 dec., din presă, nu de la sursă); VIX (20,73 miercuri, 26,23 joi, 23,25 vineri).
- La varianta cu informație nouă (R16) au revenit pe pagină: inflația din noiembrie, dobânda pe 10 ani (în ziua deciziei Fed), banii Oracle după investiții, „Ne înșelăm dacă…”, VIX. Au ieșit: „a treia cea mai slabă zi a anului”, „de circa cinci ori mai mult decât indicele”, marja Micron de 86%.
- La varianta dinainte, cardurile de sus poartă temele ediției, nu cifre: dobânda SUA pe 10 ani (5,01% → 4,88%) și petrolul (Brent −9,37%) nu mai apar pe pagină. A doua cea mai slabă săptămână din an pentru S&P 500 și a treia cea mai slabă zi (joi): verificate, nefolosite.
- Orele deciziilor BCE, Băncii Angliei și Băncii Japoniei: neconfirmate din paginile oficiale; a rămas doar ziua.
- Așteptările pentru Banca Angliei: sursele se contrazic (de la „împărțit egal” la circa 90%); în calendar apare doar decizia.
- Fluxul de numerar liber al Oracle (−5 mld. $ în trimestru): verificat, dar scos la scurtarea textului, ca termen care cerea explicație.
- Aurul și nivelurile de decontare pentru WTI: surse secundare contradictorii.
- Afirmația că marja de 86,25% anunțată de Micron ar fi un prag minim: neconfirmată.

## Newslettere și previzualizări citite ca listă de control (R16)

Citite pe 13 dec. 2026 pentru a vedea ce fapte lipseau din ediție; niciun fapt nu a fost preluat fără rândul lui din tabelul de mai sus.

- Cboe Insights, „AI's Financing Woes Rattle Wall Street” (10 dec.): toate sectoarele în scădere, inflația și Fed „fără surpriză”.
- Earnings Whispers, prin Finviz (8 dec.): Oracle, consensul și banii după investiții.
- Que (11 dec.), MLQ (11 dec.), The Company Chronicle (13 dec.), Finimize: calendarul săptămânii, consensul pentru Oracle, mișcarea dedusă din opțiuni.
- Benzinga prin TradingView, Chip Dispatch (13 dec.): Micron, consensul și opțiunile.
- TechCrunch, The Next Web, investingLive, Bisnow (10 dec.): Nscale.
- SiliconANGLE, Stocktwits, investingLive, Finviz (9–10 dec.): Broadcom.
- Căutate și negăsite: Unhedged (FT), Points of Return (Bloomberg), Axios Markets, raportul săptămânal de fluxuri al BofA. Pagina preia de la ele doar forma (de ce contează, în cifre, ce urmărești, ce ne-ar contrazice), nu conținut.

Verificate și nefolosite din această rundă: Broadcom garantează contracte de închiriere de putere de calcul pentru doi clienți, circa 50 mld. $ la finalul anului fiscal 2027 (Stocktwits); veniturile anualizate ale OpenAI, circa 50 mld. $ la final de noiembrie, cu aproape 20% sub ținta internă (Beinsure, „reportedly”); randamentul obligațiunilor CoreWeave, 15% la mijlocul lui octombrie (Bloomberg, 17 oct.; nicio cifră pentru săptămâna aceasta); vânzările cu amănuntul din SUA, miercuri, consens 0,0% (CMC Markets prin MLQ); Banca Angliei, joi; cina Trump–Xi, marți; expirarea trimestrială a opțiunilor, vineri. Pentru Banca Angliei așteptările rămân contradictorii între surse, de aceea pagina numește doar BCE și Banca Japoniei.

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

De comparat cu ce s-a întâmplat, fără a modifica textul (`WORKFLOW.md`, pasul 8). Aceasta e varianta trimisă editorului pe 13 dec. 2026 noaptea, după feedbackul „fă un indicator proprietar care să fie foarte explicativ […] fă o analiză în jurul indicatorului” (R23).

### Engleză

**The Fed raised rates. That is not what sank stocks.**

- **The Fed and inflation.** The Fed raised its rate to 4.00–4.25%. US inflation: 3.7%. Both as expected.
- **Money for AI.** Nscale stopped work on a site for Anthropic, short of financing. Broadcom's AI chip sales more than tripled.
- **Oracle and Micron.** They report on Monday and Thursday. Analysts expect revenue of $21.3bn and $61.8bn.

**Market Pulse. Every sector fell on Thursday. The S&P 500 is 9.6% below its October high.**

- After the October high, AI stocks were sold heavily, on fears that too much is being spent and that costly borrowing will slow data-centre building. On 20 November the index was 11.6% below its high.
- The recovery stopped on Thursday. The Fed and inflation held no surprise, and on Wednesday stocks stood still; after the news from Nscale, the S&P 500 lost 2.9%. The same fear, a second time: money for building AI.

- **EconoBeats Sentiment Index: 33/100, Caution.** **Prices took fright. Investors have not, yet.** On Tuesday fund managers were betting on gains as much as usual, and in Wednesday's AAII survey bulls were above average. A gap this wide has appeared on about 1% of days since 2006. In 17 of 18 cases it narrowed within a month: 10 times prices recovered, 7 times optimism gave way.

**Is there still money for AI data centres?**

- **At least $30bn is missing.** Nscale has yet to raise that much to finish the campus. Guarantee talks with Nvidia are dragging on, and Anthropic can drop the contract, worth about $45bn, if Nscale does not deliver.
- **It is not a one-off.** Nvidia's quarterly report says its partners “have experienced, and may continue to experience, delays” in raising capital.
- **The market chose; it did not sell everything.** Broadcom rose 11% after raising its 2027 forecast for AI chip sales from $115bn to $125bn. Nvidia, an investor in Nscale, fell 8%; CoreWeave and Nebius, which build data centres, fell 15% and 17%.

- **What it means. For markets.** The ECB and the Bank of Japan decide on Thursday and Friday; rises are expected. The test is Oracle, on Monday: last quarter it invested $5bn more than its business brought in. If it cuts investment, the doubt reaches the chip sellers. We are wrong if Oracle and Micron report as expected and AI stocks still fall.
- **What it means. For investors.** On Thursday a plain index fund lost too: about 95% of S&P 500 stocks fell. After the reports, option prices point to moves of about 14% in Oracle and in Micron.

### Română

**Fed a majorat dobânda. Nu asta a doborât acțiunile.**

- **Fed și inflația.** Fed a urcat dobânda la 4,00–4,25%. Inflația din SUA: 3,7%. Amândouă, cât se aștepta.
- **Banii pentru AI.** Nscale a oprit un șantier pentru Anthropic, din lipsă de finanțare. Vânzările Broadcom de cipuri AI au crescut de peste trei ori.
- **Oracle și Micron.** Raportează luni și joi. Analiștii așteaptă venituri de 21,3 și 61,8 miliarde de dolari.

**Market Pulse. Joi au scăzut toate sectoarele. S&P 500 e cu 9,6% sub maximul din octombrie.**

- După maximul din octombrie, acțiunile AI au fost vândute masiv, de teamă că se cheltuiește prea mult și că împrumuturile scumpe încetinesc construcția centrelor de date. Pe 20 noiembrie, indicele era cu 11,6% sub maxim.
- Revenirea s-a oprit joi. Fed și inflația nu au surprins, iar miercuri acțiunile au stagnat; după vestea de la Nscale, S&P 500 a pierdut 2,9%. Aceeași teamă, a doua oară: banii pentru construcția AI.

- **EconoBeats Sentiment Index: 33/100, Prudență.** **Prețurile s-au speriat. Investitorii, încă nu.** Marți, administratorii de fonduri pariau pe creștere cât de obicei, iar în sondajul AAII de miercuri optimiștii erau peste medie. O asemenea distanță a apărut în circa 1% din zilele de după 2006. În 17 din 18 cazuri s-a micșorat într-o lună: de 10 ori au revenit prețurile, de 7 ori a cedat optimismul.

**Mai sunt bani pentru centrele de date AI?**

- **Lipsesc cel puțin 30 de miliarde de dolari.** Atât are Nscale de strâns pentru campus. Garanțiile negociate cu Nvidia întârzie, iar Anthropic poate renunța la contractul de circa 45 de miliarde dacă Nscale nu livrează.
- **Nu e un caz izolat.** Nvidia scrie în raportul trimestrial că partenerii ei „au avut și pot avea în continuare întârzieri” la strângerea de capital.
- **Piața a ales, nu a vândut tot.** Broadcom a urcat cu 11% după ce și-a ridicat estimarea vânzărilor de cipuri AI pentru 2027, de la 115 la 125 de miliarde de dolari. Nvidia, investitor în Nscale, a scăzut cu 8%; constructorii de centre de date CoreWeave și Nebius, cu 15% și 17%.

- **Ce înseamnă. Pentru piețe.** BCE și Banca Japoniei decid joi și vineri; majorările sunt așteptate. Testul e Oracle, luni: trimestrul trecut a investit cu 5 miliarde de dolari mai mult decât i-a adus activitatea. Dacă reduce investițiile, îndoiala ajunge la vânzătorii de cipuri. Ne înșelăm dacă Oracle și Micron raportează cât se așteaptă, iar acțiunile AI tot scad.
- **Ce înseamnă. Pentru investitor.** Joi a pierdut și cine are doar un fond pe indice: au scăzut circa 95% din acțiunile S&P 500. După rapoarte, opțiunile arată mișcări așteptate de circa 14% la Oracle și Micron.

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
