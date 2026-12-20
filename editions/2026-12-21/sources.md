# Ediția din 21 decembrie 2026: surse și note de lucru

**Ora-limită a cercetării:** sâmbătă, 19 decembrie 2026, 22:30 (ora României). Nimic apărut după această oră nu a intrat în ediție.

Cifrele de piață vin din `data/` (descărcate cu `scripts/fetch_data.py`) și sunt calculate de `scripts/week_numbers.py` în `data/numbers.json`. Variațiile săptămânale compară închiderea de vineri, 11 decembrie, cu cea de vineri, 18 decembrie.

## Fapte și surse

| Fapt din ediție | Valoare | Sursă | Verificat |
|---|---|---|---|
| S&P 500, pe săptămână | 7.066,17 → 7.301,33 (+3,33%); luni −1,15%, marți −1,30% (6.893,46), miercuri +1,17%, joi +3,19%, vineri +1,46% | Yahoo Finance (^GSPC), `numbers.json` | da, recalculat |
| „De la minimul de marți, S&P 500 a urcat cu 5,9%” | 6.893,46 (15 dec.) → 7.301,33: +5,92% | `numbers.json`, `facts.spx_week_low` | da, recalculat |
| „E cu 6,6% sub maximul din octombrie” | −6,62% față de închiderea-record din 6 oct. 2026 (7.818,93) | `numbers.json` | da, recalculat |
| „Marți, indicele a coborât sub minimul din noiembrie, la 11,8% sub maxim” | −11,84% față de record; sub închiderea din 20 nov. (6.910,39); cea mai joasă închidere din 13 aprilie 2026 (nu e pe pagină) | `numbers.json`; Benzinga prin Longbridge dă aceeași distanță | da, recalculat |
| Prețurile producătorilor din SUA, noiembrie (BLS, marți 15 dec., 8:30 ET) | fără alimente și energie: +0,4% lunar, față de +0,2% așteptat („dublu”), 4,9% anual; total: −0,1% lunar (așteptat −0,2% după Reuters, −0,1% după Dow Jones), 5,7% anual | Reuters prin Yahoo Finance, CNBC (15 dec.) | sursă secundară, două publicații; comunicatul BLS nu a fost citit direct |
| „…investitorii se tem de noi majorări ale Fed” | CNBC: cifra „a adăugat la temerile” privind mai multe majorări în 2027; marți au scăzut toate cele 11 sectoare | CNBC, Benzinga prin Longbridge | sursă secundară. Luni indicele scăzuse deja (−1,15%), înaintea cifrei: CNBC numește pentru luni „finanțarea AI și teama de majorări”. Pagina nu spune că PPI e singura cauză |
| „Cele mai bune trei zile din aprilie 2025 încoace” | +5,92% în trei ședințe (16–18 dec.); un câștig la fel de mare pe trei ședințe, ultima dată pe 24 apr. 2025 | `numbers.json`, `facts.spx_last3_sessions`; Closing Look și The Boston Report spun același lucru | da, recalculat |
| „joi, S&P 500 a urcat cu 3,2%” (până la varianta a doua și: „cumpărătorii s-au întors la producătorii de cipuri”) | joi +3,19%, a doua cea mai bună zi din 2026 (după +4,73% pe 23 nov.); Nvidia +11,75%, fondul de semiconductori SMH +10,2% pe săptămână | Yahoo Finance; CNBC (17 dec.): „cumpărătorii au intervenit după pierderile mari din ultima lună” | da pentru cifre; cauza: sursă secundară. Alte cauze relatate, care nu sunt pe pagină: audierea secretarului Lutnick despre cipurile Nvidia ajunse în China (CNBC, Yahoo); relatări că SUA ar permite mai multe vânzări de cipuri către China (presa de stat chineză, neconfirmat de Casa Albă; Kiplinger, Benzinga); Anthropic ar negocia cipuri Nvidia de circa 17 mld. $ (Bloomberg, citit doar prin Yahoo). Nicio cauză unică |
| „Nu credem că temerile au trecut: au urcat acțiunile care scăzuseră cel mai mult, iar dobânzile, una dintre cauzele scăderii, au crescut și ele” (prima variantă: „Revenirea a corectat o vânzare exagerată”) | judecata noastră. Dobânzile ca una dintre cauzele scăderii din noiembrie: AP, 5 nov. („împrumuturile scumpe”), în `sources.md` al ediției din 14 dec.; au urcat cel mai mult acțiunile care scăzuseră cel mai mult (Nvidia +10,7% pe săptămână, −24% anul acesta; CoreWeave +36%; Nebius +26%; Oracle +24%) | `numbers.json` | interpretare, nu fapt relatat |
| „Randamentul titlurilor americane pe 10 ani a ajuns la 4,98%” | 4,88% (11 dec.) → 4,98% (18 dec.), +10 pb; zilnic: 4,86; 4,84; 4,90; 4,99; 4,98. La 2 ani: 4,81% (+7 pb) | Trezoreria SUA, curba randamentelor la paritate | da |
| Oracle, trimestrul încheiat la 30 nov. (raportat luni, 14 dec., după închidere) | venituri 22,1 mld. $ (+38%); cloud 14,3 mld. $ (+80%); numerar din activitate 6,4 mld. $; **numerar după investiții: −24,4 mld. $**; comenzi semnate (RPO) 638 mld. $; păstrează estimarea de investiții pentru anul fiscal 2027, 90–95 mld. $; „fully funded for its fiscal 2027 through fiscal 2030 investment cycle, excluding refinancing of existing debt”; **20 mld. $ strânse** din acțiuni noi (circa 10 mld. $, la 116 $ acțiunea) și obligațiuni (circa 10 mld. $) | comunicatul Oracle, anexa 99.1 la formularul 8-K din 14 dec. 2026 (sec.gov, depunerea 0001193125-26-495937) | da, sursă primară, citit direct. Din comunicat nu am citit: bilanțul (datoria), investițiile trimestrului. Nu reiese în ce zi s-au făcut emisiunile; pagina spune „a strâns”, fără dată |
| „Rezultate peste așteptări” (Oracle) | venituri 22,1 față de 21,32 mld. $ așteptate (LSEG); profit ajustat 2,04 $ față de 1,89 $ (ajutat de un câștig de 2,7 mld. $ din Ampere) | CNBC, Stocktwits prin Yahoo | consens: sursă secundară |
| Oracle: datoria (nu e pe pagină) | circa 135 mld. $ | CNBC, transcrierea Investing | sursă secundară; necitit în bilanț, de aceea nefolosit |
| Micron, trimestrul încheiat în noiembrie (raportat joi, 17 dec., după închidere) | venituri 63,61 mld. $ (13,64 mld. $ cu un an înainte: de 4,66 ori, „de peste patru ori”); estimarea pentru trimestrul în curs: 68,0 mld. $ ± 1,5; marjă brută circa 87% | comunicatul Micron, anexă la formularul 8-K (sec.gov) | da, sursă primară, citit direct |
| „Rezultate peste așteptări” (Micron) | 63,61 față de 62,12 mld. $ (Opening Bell Daily) sau circa 62 mld. $ (24/7 Wall St) | două publicații | consens: sursă secundară. Ediția din 14 dec. scria 61,8 mld. $ (consensul de atunci) |
| „Micron a scăzut vineri cu 6%, deși a avut un trimestru record” | −6,22%, la 806,37 $; pe săptămână +6,6% (miercuri +7,9%, joi +7,2%) | Yahoo Finance | da, recalculat |
| De ce a scăzut Micron (nu mai e pe pagină de la varianta a doua) | motivele relatate: creșterea estimată încetinește (6,9% față de 17,3% în trimestrul trecut), investitorii se uită la 2027 | Opening Bell Daily, 24/7 Wall St (18 dec.) | sursă secundară; pe pagină e argumentul pesimiștilor, nu poziția noastră |
| Oracle pe săptămână (nu mai e pe pagină de la varianta a doua) | +23,96% pe săptămână (marți +9,86%); −38% anul acesta | Yahoo Finance | da, recalculat |
| BCE, joi 17 dec. | cele trei dobânzi +0,25 pp; facilitatea de depozit la 2,75% (2,50% din 16 sept.), de la 23 dec.; inflație proiectată 3,1% în 2026 și 2027, 2,3% în 2028 | comunicatul BCE, ecb.europa.eu | da, citit direct |
| Banca Japoniei, vineri 18 dec. | dobânda la o zi „în jur de 1,5%” (1,25% înainte), vot 7–2, de la 21 dec. | comunicatul Băncii Japoniei (PDF), boj.or.jp | da, citit direct |
| „…cum se aștepta” | sondajele Reuters dinainte (toți economiștii); „as widely expected” | Reuters (ediția din 14 dec.), PiQ | sursă secundară |
| Fed, 9 dec. | 4,00–4,25%; proiecția mediană pentru inflația PCE fără alimente și energie: 3,3% la finalul lui 2026, **2,7% la finalul lui 2027**; dobânda: 4,1 / 4,6 / 4,1 | comunicatul și proiecțiile FOMC (fomcprojtabl20261209), federalreserve.gov | da, citit direct |
| „Piața estimează la 84% probabilitatea ca Fed să majoreze din nou dobânda pe 27 ianuarie” | contractul futures pe dobânda Fed pentru februarie 2027: 4,35% dedus, față de dobânda efectivă de 4,14% (17 dec.): 0,21 pp din 0,25 = 84% (80% cu o săptămână înainte) | calcul propriu (`facts.fed_next_meeting`), din Yahoo Finance (ZQG27) și Fed New York (EFFR); o previzualizare dă aceeași cifră | da, recalculat; ședința din 26–27 ian. e „tentative” în calendarul Fed |
| Inflația PCE din noiembrie, miercuri 23 dec., 8:30 ET | „Personal Income and Outlays”, împreună cu a treia estimare a PIB-ului din T3 | calendarul BEA | da, citit direct |
| „…inflația din SUA fără alimente și energie, estimată la 3,3%, ca în octombrie” | octombrie (BEA): PCE fără alimente și energie 3,3% anual, +0,3% lunar; total 3,8% anual. Consensul pentru noiembrie: 3,3% anual, +0,2% lunar | BEA (octombrie), citit direct; Trading Economics (consens) | consensul: o singură sursă secundară. Alte estimări: Trading Economics 3,4% / +0,3%; Goldman +0,21%, BofA +0,25% (prin presă). Unii văd 3,4% |
| „Joi, bursa se închide mai devreme” | joi 24 dec.: închidere la 13:00 New York (20:00 în România); vineri 25 dec.: închis | calendarul NYSE | da, citit direct |
| „În octombrie, când S&P 500 a atins maximul, randamentul pe 10 ani era 5,3%” | 5,27% pe 6 oct. 2026 | Trezoreria SUA; `facts.ust10_on_spx_record_day` | da |
| „…randamentul pe 10 ani ar putea trece din nou de 5%” | ultima oară peste 5%: 8 dec. (5,01%) | Trezoreria SUA | da; propoziția e o condiție, nu o prognoză |
| „S&P 500 a urcat cu 3,3%, dar indicele în care toate companiile au aceeași pondere, cu doar 1,5%: creșterea a venit de la câteva companii mari, nu de la toată bursa” (a doua parte e judecata noastră) | RSP +1,48%; ^GSPC +3,33%; XLK +7,82%; XLV −0,79%; XLB −1,81% (și bunurile de bază, XLP −0,16%) | Yahoo Finance, `numbers.json` (fondul RSP adăugat la această ediție) | da, recalculat |
| Indicele de sentiment EconoBeats (versiunea 2), la închiderea din 18 dec. 2026 | 41,9 din 100, „prudență”. Grupele: prețuri 27,3; opțiuni 50,7; poziții și sondaje 47,6. Sub această citire sau la ea: 31,1% din zilele de după 2005 | `scripts/sentiment_index.py` → `data/sentiment_index.json` | da, recalculat; metoda e a noastră |
| Cele nouă măsuri, 18 dec. | S&P 500 cu 3,23% sub media pe 125 de zile (16,1); 3 din 11 fonduri sectoriale peste media pe 50 de zile: XLY, XLRE, XLC (19,0); acțiuni minus obligațiuni lungi (46,1); credit (27,9); VIX 17,39 (53,2); VIX / VIX3M 0,857 (70,8); SKEW 147,39 (28,1); administratorii de active, net lung 35,7% din pozițiile deschise, raportul CFTC din 14 dec. (40,2); AAII optimiști minus pesimiști −1,0 pp, publicat 17 dec. (55,0) | Yahoo Finance, CFTC, AAII | da. Fișierul CFTC are și un raport din 16 dec. (33,6%), publicat prea târziu pentru regula de trei zile: nu e în citire |
| „VIX a coborât la 17,4” | 17,39 vineri (−25% pe săptămână; cea mai joasă închidere din 4 nov., nu e pe pagină) | Yahoo Finance (^VIX) | da |
| „Din 2006, o situație asemănătoare a apărut de 23 de ori; după o lună, S&P 500 era mai sus în 15 cazuri, cam cât de obicei” | episoade în care grupa „opțiuni” e cu cel puțin 20 de puncte peste grupa „prețuri”, iar „prețuri” e sub 30 (acum: 23,4 puncte, prețuri 27,3); prima zi a fiecărui episod, episoade la minimum 63 de zile de tranzacționare unul de altul: 23 cu urmarea cunoscută. După 21 de zile distanța era mai mică în 21 (în 17, mai ales pentru că a urcat grupa „prețuri”); S&P 500 era mai sus în 15 din 23 (65%), față de 66% în orice zi | `data/sentiment_index.json`, `analysis.options_minus_prices` (statistică adăugată la această ediție) | da, recalculat. Pragurile (20 și 30) le-am fixat eu, rotunde, înainte de a vedea rezultatele; cu praguri apropiate (23/30, 25/30, 20/35) cifrele sunt aproape aceleași |
| Sondajul AAII (nu mai e pe pagină de la varianta a doua; e în indice) | săptămâna încheiată miercuri, 16 dec., publicat 17 dec.: optimiști 39,2%, neutri 20,6%, pesimiști 40,2% (cu o săptămână înainte: 41,5 / 22,6 / 35,8) | pagina de rezultate AAII (aaii.com/sentimentsurvey/sent_results), citită printr-un agent; `data/sentiment.json` | da, citit la sursă. Fișierul `sentiment.xls` descărcat se oprea în septembrie și nu a fost folosit |
| S&P 500, graficul (portocaliu: 14–18 dec.) | închiderile zilnice din ultimele șase luni, până la 18 decembrie 2026; maxim 7.818,93 (6 oct.); ultima închidere 7.301,33 | Yahoo Finance, `data/daily.csv` | da |

## Ce nu a intrat în ediție

- Petrolul: Brent 90,02 $ (+6,2% pe săptămână; marți 83,17 $), după atacuri asupra unor petroliere în Orientul Mijlociu (numărul diferă între surse: patru, cinci, opt). E a doua săptămână la rând în care o mișcare mare a petrolului nu apare pe pagină.
- Dolarul (DXY 106,29; maximul închiderilor pe 12 luni, 106,62, pe 16 dec.), yenul (161,50 pentru un dolar, după majorarea Băncii Japoniei), aurul (−1,8%), bitcoin.
- Anthropic ar negocia cumpărarea de cipuri Nvidia de circa 17 mld. $ (Bloomberg, 16 dec.): citit doar prin Yahoo, neconfirmat de companii; scos din argumentul optimiștilor, unde era în plan.
- Cererile de șomaj (181.000), vânzările cu amănuntul, cererea Micron pentru 2027 („sold out” la memoria HBM), programul de răscumpărări Micron (+36 mld. $), comenzile noi ale Oracle (42 mld. $, cu Google, Meta și alții), scăderea comenzilor semnate ale Oracle de la 664 la 638 mld. $ (consens 691,8 mld. $; sursă secundară).
- Încrederea consumatorilor (Conference Board, marți 22 dec.), licitațiile Trezoreriei, modificarea componenței indicilor de luni: verificate în calendar, fără loc pe pagină. Valoarea precedentă și consensul pentru încrederea consumatorilor: negăsite.
- „S&P 500 merge spre a patra lună de scădere la rând”: doar un titlu, neverificat; nefolosit.
- „Micron a scăzut în medie cu 15% în săptămâna de după ultimele patru rapoarte peste așteptări” (24/7 Wall St): o singură sursă, neverificat; nefolosit.
- „Doar circa un sfert din acțiunile S&P 500 sunt peste ambele medii, pe 50 și pe 200 de zile” (o previzualizare): neverificat; pe pagină e măsura noastră (3 din 11 sectoare).
- Titlul nu are cifre: „aproape 6% în trei zile” ar fi repetat titlul din „Market Pulse” (un fapt apare o singură dată).
- „De la 4,88%” (nivelul de acum o săptămână al randamentului la 10 ani) a ieșit la scurtare; pagina spune doar „a urcat însă la 4,98%”.
- Nscale: nicio veste despre închiderea finanțării (tot „T1 2027”, sursă secundară).

## Newslettere și previzualizări citite ca listă de control (R16)

Citite pe 19 dec. 2026; niciun fapt nu a fost preluat fără rândul lui din tabelul de mai sus.

- Closing Look (18 dec.): „cel mai bun raliu de trei zile din aprilie 2025”, 80% din acțiunile S&P 500 în creștere vineri.
- Leafy, „ECFA morning brief” (18 dec.): indicele cu ponderi egale a urcat joi cam jumătate cât S&P 500; Hammack (Fed Cleveland) lasă deschise noi majorări.
- Opening Bell Daily (18 dec.): Micron, consensul și motivele scăderii.
- TruthSayer (18 dec.), 24/7 Wall St (18 dec.), The Boston Report (19 dec.): argumentele pentru și contra durabilității revenirii.
- Ce spun că ține revenirea: s-a lărgit, minimul a fost apărat, cererea e solidă. Ce spun că nu ține: indicele cu ponderi egale a urcat pe jumătate, dobânzile lungi la 5%, șansele unei majorări în ianuarie, atacurile asupra petrolierelor, Micron a scăzut după un trimestru record.
- Necitite (au refuzat cererile automate): AP, FXStreet, babypips.

## Temele comparate

| Temă | De ce săptămâna aceasta | Ce așteaptă deja investitorii | Ce ar putea surprinde | Active |
|---|---|---|---|---|
| A. S-a terminat vânzarea acțiunilor AI? | Oracle și Micron au raportat; cele mai mari mișcări au fost aici | rezultatele sunt cunoscute | nimic programat în săptămâna care vine | cipuri, infrastructura AI |
| **B. Ține revenirea dacă dobânzile mai urcă? (aleasă)** | trei bănci centrale au majorat în zece zile; randamentul la 10 ani a urcat în aceeași săptămână cu acțiunile; miercuri apare inflația PCE | 3,3% fără alimente și energie; 84% pentru o majorare a Fed în ianuarie | o cifră peste sau sub 3,3% | randamente, acțiunile AI, dolar |
| C. Săptămâna de Crăciun | ședințe puține, volum mic | puține știri | mișcări mari pe volum mic | toate |
| D. Petrolul la 90 de dolari | atacuri asupra petrolierelor | neclar | escaladare sau acord | petrol, inflație |

B a fost aleasă pentru că leagă mișcarea săptămânii de singurul eveniment programat care poate schimba așteptările (inflația de miercuri) și pentru că la A nu mai urmează niciun rezultat. D rămâne de urmărit: a doua săptămână cu mișcări mari.

## Ce s-a întâmplat cu condiția din ediția trecută

Ediția din 14 dec.: „Testul e Oracle, luni […] Dacă reduce investițiile, îndoiala ajunge la vânzătorii de cipuri. […] Ne înșelăm dacă Oracle și Micron raportează cât se așteaptă, iar acțiunile AI tot scad.” Oracle nu a redus investițiile; amândouă au raportat peste așteptări; acțiunile AI au urcat (Oracle +24%, Nvidia +11%, CoreWeave +36%, Nebius +26%, Broadcom +11%), după două zile de scădere. Detalii în `feedback.md`.

## Varianta a doua, 20 dec. 2026

După feedbackul editorului („Interpretarile merita facute mai clare, nu sunt asa bine exprimate iar traducerea in romana e facuta prost”), textul a fost rescris: româna direct în română, apoi engleza după ea; fiecare interpretare, ca propoziție întreagă (ce credem, pe ce ne sprijinim, ce urmează). Faptele și cifrele sunt aceleași din tabel.

- **Interpretări, nu fapte (judecata noastră):** „Nu credem că temerile au trecut…”; „Panica a trecut, încrederea nu s-a întors” (se sprijină pe VIX 17,4 și pe 3 din 11 sectoare peste media pe 50 de zile); „Cu cât dobânzile cresc, cu atât banii aceștia costă mai mult”; „O cifră mai mare ar face mai probabilă o nouă majorare a Fed […] Atunci ne așteptăm ca acțiunile AI să scadă; ne înșelăm dacă urcă în continuare” (o așteptare condiționată, nu o prognoză a cifrei); „creșterea a venit de la câteva companii mari, nu de la toată bursa” (indicele cu ponderi egale +1,5% față de +3,3%; fondul sectorului tehnologic +7,8%; semiconductorii +10,2%).
- **Ca să încapă propozițiile întregi au ieșit de pe pagină** (rămân verificate în tabel): estimarea Micron pentru trimestrul în curs (68 mld. $) și veniturile ei „de peste patru ori” mai mari; Oracle +24% pe săptămână; proiecția Fed de 2,7% pentru 2027; fondul de tehnologie +7,8% și sectoarele care au scăzut; cifrele sondajului AAII; „în 21 din 23 de episoade distanța s-a micșorat” (greu de înțeles fără metodă; a rămas ce a făcut S&P 500); „cumpărătorii s-au întors la producătorii de cipuri”; „vineri e închisă”; Fed din cardul băncilor centrale.
- Căderea Micron de vineri a trecut din argumentul pesimiștilor în cardul „Oracle și Micron”; pesimiștii au rămas cu o singură dovadă (probabilitatea majorării din ianuarie), optimiștii cu două.
- Titlul: „Bursa și-a revenit. Dobânzile au crescut din nou.” (înainte: „Acțiunile au revenit în trei zile. Dobânzile au urcat și ele.”).


## Ce s-a publicat, cuvânt cu cuvânt

De comparat cu ce se întâmplă, fără a modifica textul (`WORKFLOW.md`, pasul 8). Varianta a doua, trimisă editorului pe 20 dec. 2026. Prima variantă (19 dec.) e în istoricul git (commitul `5d0043d`).

### Română

**Bursa și-a revenit. Dobânzile au crescut din nou.**

- **Oracle și Micron.** Rezultate peste așteptări. Oracle nu își reduce investițiile; Micron a scăzut vineri cu 6%, deși a avut un trimestru record.
- **Băncile centrale.** BCE a majorat dobânda la 2,75%, iar Banca Japoniei la 1,5%, cum se aștepta.
- **Săptămâna de Crăciun.** Miercuri apare inflația din SUA fără alimente și energie, estimată la 3,3%, ca în octombrie. Joi, bursa se închide mai devreme.

**Market Pulse. De la minimul de marți, S&P 500 a urcat cu 5,9%. E cu 6,6% sub maximul din octombrie.**

- Marți, indicele a coborât sub minimul din noiembrie, la 11,8% sub maxim, după ce prețurile de producție fără alimente și energie au crescut dublu față de estimări: investitorii se tem de noi majorări ale Fed.
- Au urmat cele mai bune trei zile din aprilie 2025 încoace; joi, S&P 500 a urcat cu 3,2%. Nu credem că temerile au trecut: au urcat acțiunile care scăzuseră cel mai mult, iar dobânzile, una dintre cauzele scăderii, au crescut și ele. Randamentul titlurilor americane pe 10 ani a ajuns la 4,98%.

- **EconoBeats Sentiment Index: 42/100, Prudență.** **Panica a trecut, încrederea nu s-a întors.** Protecția împotriva scăderilor s-a ieftinit: VIX a coborât la 17,4. Dar numai 3 din 11 sectoare sunt peste media pe 50 de zile. Din 2006, o situație asemănătoare a apărut de 23 de ori; după o lună, S&P 500 era mai sus în 15 cazuri, cam cât de obicei.

**Rezistă revenirea dacă dobânzile mai cresc?**

- **Centrele de date AI se construiesc cu bani atrași din piață.** Într-un trimestru, Oracle a cheltuit cu 24,4 miliarde de dolari mai mult decât a încasat și a atras 20 de miliarde prin emisiuni de acțiuni și obligațiuni. Cu cât dobânzile cresc, cu atât banii aceștia costă mai mult.

- **Bulls vs Bears. Optimiștii: bursa a crescut și cu dobânzi mai mari.** În octombrie, când S&P 500 a atins maximul, randamentul pe 10 ani era 5,3%. Oracle spune că are asigurată finanțarea până în 2030.
- **Bulls vs Bears. Pesimiștii: împrumuturile se scumpesc.** Piața estimează la 84% probabilitatea ca Fed să majoreze din nou dobânda pe 27 ianuarie.

- **Ce înseamnă. Pentru piețe.** Miercuri aflăm dacă inflația a rămas la 3,3%. O cifră mai mare ar face mai probabilă o nouă majorare a Fed, iar randamentul pe 10 ani ar putea trece din nou de 5%. Atunci ne așteptăm ca acțiunile AI să scadă; ne înșelăm dacă urcă în continuare.
- **Ce înseamnă. Pentru investitor.** S&P 500 a urcat cu 3,3%, dar indicele în care toate companiile au aceeași pondere, cu doar 1,5%: creșterea a venit de la câteva companii mari, nu de la toată bursa.

### Engleză

**Stocks bounced back. Rates rose again.**

- **Oracle and Micron.** Both beat expectations. Oracle is not cutting investment; Micron fell 6% on Friday despite a record quarter.
- **Central banks.** The ECB raised its rate to 2.75% and the Bank of Japan to 1.5%, as expected.
- **Christmas week.** Wednesday: US inflation excluding food and energy, forecast at 3.3%, as in October. Thursday: the market closes early.

**Market Pulse. From Tuesday's low, the S&P 500 has risen 5.9%. It is 6.6% below its October high.**

- On Tuesday the index fell below its November low, to 11.8% under the high, after producer prices excluding food and energy rose twice as fast as forecast: investors fear more Fed rate rises.
- The best three days since April 2025 followed; on Thursday the S&P 500 rose 3.2%. We do not think the fears have gone: the stocks that rebounded had fallen most, and rates, one cause of the sell-off, rose too. The 10-year Treasury yield reached 4.98%.

- **EconoBeats Sentiment Index: 42/100, Caution.** **The panic has passed; confidence has not returned.** Protection against falls got cheaper: the VIX dropped to 17.4. But only 3 of 11 sectors are above their 50-day average. Since 2006 a similar situation has occurred 23 times; a month later the S&P 500 was higher in 15, as often as usual.

**Can the rebound last if rates keep rising?**

- **AI data centres are built with money raised in the market.** In one quarter, Oracle spent $24.4 billion more than it took in and raised $20 billion by issuing shares and bonds. The higher rates go, the more that money costs.

- **Bulls vs Bears. Bulls: stocks have risen with higher rates before.** In October, when the S&P 500 hit its high, the 10-year yield was 5.3%. Oracle says its funding is secured through 2030.
- **Bulls vs Bears. Bears: borrowing is getting dearer.** The market puts the probability of another Fed rate rise on 27 January at 84%.

- **What it means. For markets.** On Wednesday we learn whether inflation stayed at 3.3%. A higher figure would make another Fed rate rise more likely, and the 10-year yield could move back above 5%. In that case we expect AI stocks to fall; we are wrong if they rise.
- **What it means. For investors.** The S&P 500 rose 3.3%, but the index in which every company has the same weight rose only 1.5%: the gains came from a few large companies, not from the whole market.
