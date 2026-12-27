# Market Update: jurnalul deciziilor

Un rând pentru fiecare dată când poarta A s-a deschis (`scripts/update_check.py`) sau când un eveniment de pe lista verificată de mână a avut loc, fie că raportul s-a trimis, fie că nu. Regulile: `WORKFLOW.md`, pasul 10.

Poarta B: 1 = cauza poate fi numită și verificată, și se potrivește cu prețurile zilei; 2 = investitorul are o întrebare care nu poate aștepta până luni; 3 = avem un răspuns cu prag verificabil.

| Închiderea | Poarta A | B1 | B2 | B3 | Decizia | Ce a urmat |
|---|---|---|---|---|---|---|
| marți, 15 dec. 2026 | S&P 500 la cea mai joasă închidere din 126 de ședințe (6.893,46) | da, cu rezervă: cifra de inflație e din surse secundare, iar randamentele au coborât în acea zi | da: condiția ediției din 14 dec. era pe jumătate împlinită (Oracle peste așteptări, Nvidia −3,6%) | da: „Credem că nu începe o scădere mai mare; ne înșelăm dacă VIX închide peste 30 până vineri” | **model, netrimis**, scris pe 22 dec. 2026 ca să arate formatul (în istoricul git: commit `9b15031`, `updates/2026-12-16/`; înlocuit în aceeași zi de exemplul pe datele din 22 dec.) | VIX a închis vineri, 18 dec., la 17,39; S&P 500 la 7.301,33 (+5,92% de marți). Nu e o dovadă: modelul a fost scris după |

Săptămâna 21–24 dec. 2026: la închiderea de luni, 21 dec. (S&P 500 7.349,16, +0,66%; VIX 17,00), poarta A nu s-a deschis. Verificat pe 22 dec., în timpul ședinței de marți. `updates/2026-12-22/` e un exemplu de format pe această închidere, făcut la cererea editorului („Refă pe datele de azi”); nu e un raport și nu s-a trimis.

Notat pe 27 dec. 2026: poarta A nu s-a deschis nici la închiderile de marți, miercuri și joi (22–24 dec.; cea mai mare mișcare: −0,42% marți). Pragul din exemplul de format („sub 7.121 până la ediția de luni”) nu a fost atins: cea mai joasă închidere a fost 7.318,07, pe 22 dec.
