# Industry Research: metodele de calcul

Tot ce apare ca cifră sau ca grafic într-un raport e calculat de `engine/calc.py` din fișierele din `data/` sau e citit de mână la sursă și notat în `data/manual.json` cu sursa și data. Nicio cifră nu se tastează în text: textul o cere prin `{nume}`, iar registrul `kpis.json` spune de unde vine. Parametrii fiecărei ediții stau în `industry.json` → `analysis`.

## Ciclul industriei

- **Seria ciclului** (`cycle_series`): seria lunară care măsoară activitatea industriei (la construcții rezidențiale: locuințele începute). Se folosește media ei pe trei luni.
- **Faza**: regula indicatorilor de ciclu din platforma EconoBeats, aplicată seriei industriei. Nivelul = distanța mediei pe trei luni față de tendință; direcția = schimbarea acestei distanțe în trei luni. Expansion: peste tendință și în urcare. Slowdown: peste tendință, fără urcare. Contraction: sub tendință, fără urcare. Recovery: sub tendință și în urcare.
- **Tendința** (`cycle_trend`): `average` = media ultimilor zece ani, calculată doar din luni trecute (pentru serii fără creștere pe termen lung: unități construite, dobânzi); `loglinear` = dreapta potrivită pe ultimii zece ani (pentru serii care cresc: vânzări în bani).
- **Scăderile** (downturns): șiruri de cel puțin `min_downturn_months` luni în care media pe trei luni e sub cea de acum un an. Din ele vin numărul scăderilor, durata și adâncimea mediană, cea mai adâncă și luna curentă a scăderii de acum.
- **Curba desenată a ciclului** (pagina 5): poziția unui punct pe curbă e un unghi calculat din nivel și din direcție, fiecare împărțit la abaterea lui standard din istoric (0° = minim, 90° = trece de tendință în sus, 180° = vârf, 270° = trece de tendință în jos). Economia e așezată la fel, din indicatorul compus OECD (nivelul minus 100 și schimbarea lunară). Unghiul servește doar desenului; nu se citează ca cifră, iar pagina spune că e un desen, nu o măsurătoare.
- Faza se schimbă des când seria stă aproape de tendința ei. De aceea istoricul nu se colorează pe faze; se arată seria față de media ei pe zece ani.

## Indicatorii care se mișcă înainte

- Pentru fiecare pereche din `lead_lag`: corelația dintre indicator în luna t și țintă în luna t + k, pentru k de la 0 la `max_lead`. Se raportează avansul cu cea mai mare corelație, corelația din aceeași lună (pentru comparație) și numărul de luni folosite.
- Transformări: `yoy3` = creșterea față de acum un an a mediei pe trei luni; `diff12` = schimbarea față de acum un an (pentru dobânzi); `invert` când relația e inversă.
- Punctele de întoarcere: pentru fiecare scădere a industriei, cu câte luni înainte a devenit negativă creșterea anuală a indicatorului.
- Limite, de spus pe pagină: o corelație nu e o cauză; avansul e o medie pe tot istoricul; seriile oficiale se revizuiesc; unele serii au istoric scurt.
- O relație care nu se confirmă pe date se scrie ca neconfirmată, nu se scoate.

## Industrie, sector, piață

- Trei serii de randament total, în aceeași monedă, aduse la 100 cu trei ani înaintea datei de referință: prețurile ajustate (dividende reinvestite) ale unor fonduri folosite ca aproximare (`performance` în `industry.json`).
- Randamente: de la începutul anului, pe un an, pe trei ani anualizat, toate până la data de referință.
- Pe pagină se numesc fondurile și limita lor (de exemplu: fondul industriei cuprinde și furnizori). Performanța bursieră nu e activitatea industriei.

## Companiile

- Situațiile financiare anuale, trimestriale și pe ultimele douăsprezece luni, așa cum le distribuie furnizorul de date (sursă secundară; numită ca atare în registru). Monedele se convertesc la cursul ultimei luni.
- Verigile lanțului (`layers`): mediana companiilor listate din fiecare verigă. Când o verigă are una sau două companii, pagina o spune.
- Tabelul comparativ: valoarea de piață, marja operațională, rentabilitatea capitalului propriu, datoria netă raportată la capital, prețul față de valoarea contabilă, P/E estimat.

## Ce presupune prețul

- `priced_in.method = "pb_roe"` (companii evaluate pe capitalul propriu): rentabilitatea capitalului propriu care, păstrată pentru totdeauna, justifică prețul de azi față de valoarea contabilă: P/B = (ROE − g) / (r − g), cu randamentul cerut r și creșterea g din configurație (10% și 3%). Rezultatul depinde direct de aceste două presupuneri; pagina le numește.
- Cealaltă metodă (`implied_growth`): creșterea fluxului de numerar liber care justifică valoarea de azi, pe zece ani.
- Nu se calculează „valoare justă” și nu se dau ținte de preț.

## Citirile EconoBeats

Se iau ca atare, cu luna fiecăreia, din ce publică platforma. O citire care nu a putut fi luată nu se arată; nu se reconstituie și nu se inventează scoruri. Business Cycle pentru economia țării analizate se calculează cu regula platformei din indicatorul compus OECD.

## Scenariile

Trei drumuri descrise prin condiția care le produce și prin ce s-ar vedea în date. Fără probabilități.

## Timpul de citire și suprafața

- Timp de citire = cuvintele de citit / 238 pe minut (media citirii în gând a textelor de non-ficțiune în engleză) + 10 secunde pentru fiecare grafic, schemă sau fotografie adnotată + 3 secunde pentru fiecare fotografie simplă. Nu se numără subsolul, textele din interiorul graficelor și creditele fotografiilor. Celulele tabelelor se numără ca text.
- Suprafața: partea din pagină ocupată de fotografii, de grafice, tabele și scheme, și restul (text și spațiu). Harta sectorului, casetele cu cifre mari, lanțurile de pași și marginile fișelor intră la „rest”, deci cifrele sunt mai mici decât impresia vizuală; se raportează așa cum ies.

## Fotografiile

`engine/commons.py` citește licența de pe pagina fișierului și acceptă doar domeniul public, CC0, CC BY și CC BY-SA. Autorul și licența se tipăresc în subsolul paginii pe care apare fotografia. Copiile locale sunt micșorate pentru tipar; adresa originalului rămâne în registru.
