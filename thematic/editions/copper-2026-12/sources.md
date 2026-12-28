# Thematic Report · Cupru · 28 decembrie 2026: surse și verificări

**Ora-limită a datelor.** London Metal Exchange: 24 decembrie 2026 (bursa a fost închisă pe 25 și 28 decembrie). New York (COMEX, acțiuni, indici): închiderea din 28 decembrie 2026. Banca Mondială: lunar până în noiembrie 2026; luna decembrie e media zilnică de la Londra până pe 24 decembrie și e marcată ca lună în curs în `data/study.json`.

**Stare.** Prima variantă a tipului de raport, nepublicată. Nimic nu a fost încărcat în platformă.

## Cifre calculate de noi (`scripts/copper_study.py` → `data/study.json`)

| Cifra din raport | Cum e calculată | Date |
|---|---|---|
| Record USD 14.850 (17 aug. 2026), acum USD 11.946 (24 dec.), −19,6%; minim USD 11.510,50 (15 dec.) | prețul cash de decontare LME, zilnic | `data/lme_daily.csv` (LME, publicat de Westmetall); recordul și minimul coincid cu cele din comunicatul ICSG din 23 dec. 2026 |
| +43,6% în 2025; −4,5% în 2026 | sfârșit de an față de sfârșit de an (2026: 24 dec.) | la fel |
| Noiembrie −15,7%, cea mai mare scădere lunară din septembrie 2011 | sfârșit de lună față de sfârșit de lună | la fel |
| −4,7% între 8 și 14 septembrie | preț cash, 14 sept. față de 8 sept. | la fel |
| Stocurile de la Londra scăzuseră cu o treime din iunie | 329.225 t (30 iun.) → 207.825 t (17 aug.) | la fel |
| Corelația cu S&P 500: 0,71 în 2026, cea mai mare din 26 de ani (2001–2026); 0,65 în 2020; media anilor dinainte 0,36 | corelația variațiilor săptămânale, cupru COMEX (contract continuu) și S&P 500, pe ani calendaristici | `data/daily.csv` (Yahoo Finance) |
| Cupru / aluminiu: 4,74 în octombrie 2026 (record din 1960), 4,24 în noiembrie, media 2,16 | raportul prețurilor lunare | `data/worldbank_monthly.csv` |
| Nouă cazuri de „record lunar, apoi scădere de cel puțin 15%” din 1960; mediana până la următorul record 49 de luni; o singură dată în mai puțin de 14 luni; în 5 din 9 prețul a pierdut peste jumătate | prețul lunar nominal al Băncii Mondiale; recordurile: 1960M02, 1964M11, 1966M04, 1974M04, 1988M12, 2006M05, 2008M04, 2011M02, 2022M03; luni până la următorul record: 49, 11, 87, 175, 198, 22, 32, 123, 43 | la fel |
| De la 9 sept.: cupru COMEX −19,5%, Global X Copper Miners −36,3%, dolarul +7,7% | închidere la închidere, până pe 28 dec. | `data/daily.csv` |
| Acțiunile producătorilor de cipuri −12,3% în noiembrie | fondul iShares Semiconductor (SOXX), sfârșit de lună | la fel |
| Centrele de date „în jur de 4%” (S&P Global) | 1,1 mil. t / 28,2 mil. t consum 2025 (ICSG) | împărțire proprie |
| „Cu peste o treime mai sus” | USD 11.946 / USD 8.800 | împărțire proprie |

## Fapte citite de noi la sursă

| Fapt | Sursa |
|---|---|
| Producția minelor ian.–oct. 2026: −0,5% (Chile −8%); consum +1% (China +2%, restul lumii −0,5%); stocurile burselor 1.122.555 t la sfârșitul lui noiembrie, cele mai mari din aprilie 2003, +51% față de sfârșitul lui 2025 (744.115 t) | ICSG, comunicatul lunar din 23 dec. 2026 |
| Consum 28.590 mii t în 2026 (+1,5%), 29.305 mii t în 2027 (+2,5%); China 59% din consum; surplus 104.000 t în 2026 și 368.000 t în 2027 | ICSG, prognoza din 14 oct. 2026 |
| Minereul din Chile: 1,29% (2000), 0,58% (2025); de 2,2 ori mai mult minereu pe tonă | CESCO, studiul din 30 oct. 2026, pe datele Cochilco |
| Centrele de date: 250–550 mii t în 2030, 1–2% din cerere | Agenția Internațională a Energiei, Global Critical Minerals Outlook 2025 (PDF) |
| În jur de 17 ani de la descoperire la producție; 5% din zăcămintele ultimilor 35 de ani, găsite în ultimul deceniu; cererea +25% până în 2040 | Agenția Internațională a Energiei, ediția 2026, citată de Mining.com |
| State Grid: CNY 4.000 mld. pentru 2026–2030, +40% | China Daily |
| Taxa de referință a topitoriilor: 80 (2024), 21,25 (2025), 0 (2026); piața liberă −172 pe 18 dec. (Argus) | Reuters, prin Mining.com |
| 83 kg de cupru într-o mașină electrică, 23 kg într-una cu motor termic | International Copper Association (fișă din 2017) |
| Stocuri: New York 65,3%, Londra 31,2%, Shanghai 3,5% | Cochilco, raportul săptămânal din 24 dec. 2026 |
| Grasberg la aproximativ 67% din ritmul normal; 80% la mijlocul lui 2027; capacitate deplină la sfârșitul lui 2027 | Freeport-McMoRan, comunicatul din 2 oct. 2026 |
| Extinderea minei Bagdad: preț necesar de aproximativ USD 4,00 pe livră (≈ USD 8.800 pe tonă) | Freeport-McMoRan, comunicatul din 23 apr. 2026 |
| S&P Global: 1,1 mil. t în centre de date și rețeaua lor în 2025 | rubrica Reuters care citează studiul |
| Fed: dobânda la 4,00–4,25% pe 9 dec. 2026 | ediția Market Outlook din 14 dec. 2026 |

## Fapte luate din relatări, neverificate de noi la sursa primară

De verificat înainte de o publicare; în text sunt atribuite instituției care le-a spus.

- Împărțirea pe utilizări (25 / 22 / 18 / 15 / 11 / 9%): ICSG World Copper Factbook, citită de pe pagina redată, nu din fișierul original.
- S&P Global: 42 de milioane de tone în 2040, +50% (comunicatul nu a putut fi deschis).
- Goldman Sachs: preț mediu de USD 15.400 în 2027. Macquarie: surplus de peste 700.000 t din 2027. BHP: deficit de durată din jurul lui 2028.
- Nvidia: cu 45% mai puțin cupru la 800 de volți (afirmația producătorului).
- Aluminiul conduce 61% din cât conduce cuprul; pragul de 3,5–4 de la care înlocuirea devine rentabilă (Reuters, Mysteel); înlocuirea netă de aproximativ 1% din cerere pe an (ICA / DMM).
- Tariful american: 50% pe produsele din cupru din 2025; propunerea de 15% pe cuprul rafinat de la 1 ianuarie 2027, nedecisă (Reuters, 10 sept. 2026).

## Cifre din presă pe care nu le-am folosit

Reuters a dat pentru 10 septembrie și 29 ianuarie alte niveluri (14.875 și 14.527,50) decât seria noastră: sunt alt contract sau prețuri din timpul zilei. Raportul folosește o singură serie, prețul cash de decontare, și o numește.

## Fotografii (`images.json`)

| Pagina | Imagine | Autor și licență |
|---|---|---|
| 1 | Mina Chuquicamata, Chile, 2016 | Diego Delso, delso.photo, CC BY-SA 4.0 (Wikimedia Commons); decupată și întunecată |
| 3 | Camioane de mină, Chuquicamata, 2016 | Diego Delso, delso.photo, CC BY-SA 4.0; decupată și întunecată |
| 2 | Luminile orașelor din sudul Japoniei, de pe Stația Spațială, 2025 (iss073e0824492) | NASA Image and Video Library; fotograf: Kimiya Yui. NASA nu revendică drepturi de autor pe imaginile ei; fotograful e astronaut al agenției japoneze, de aceea e numit |
| 5 | Mina Bingham Canyon, din orbită (ISS015-E-29867) | NASA, domeniu public |

Licența CC BY-SA cere numele autorului, mențiunea licenței și a modificărilor (sunt pe ultima pagină) și ca imaginea modificată să rămână sub aceeași licență.

## Ce spune raportul și cum se verifică

Poziția: „Credem că 2027 nu aduce un nou record.” Condiția: prețul cash de la Londra închide peste USD 14.850 pe tonă până la 31 decembrie 2027. Semne mai devreme: stocurile burselor sub 744.000 t; ICSG trece la deficit în prognoza de primăvară.
