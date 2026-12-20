# EconoBeats Industry Research

Publicație separată de Market Outlook, făcută cu același sistem de pagini (Jinja2 → HTML → Chromium → PDF A4) și cu aceeași identitate (`template/edition.css`, fontul Geist, albastrul din siglă, portocaliul de accent). Nimic din newsletter nu a fost modificat: tot ce ține de Industry Research stă în acest folder.

Un raport are **cel mult 7 pagini**, fără copertă, cuprins, anexe sau pagină de bibliografie. Regulile editoriale sunt în `SPEC.md`, metodele de calcul în `METHODOLOGY.md`, iar cuvintele lui Robert despre aspect și conținut în `feedback.md`.

## Ce este unde

| Loc | Ce conține |
|---|---|
| `engine/fetch_data.py` | descarcă datele unei ediții (prețuri, situații financiare, indicatorul OECD) în `data/` |
| `engine/calc.py` | toate calculele: ciclul, avansul indicatorilor, performanța, companiile, ce presupune prețul; scrie `data/calc.json` și câte un set de date pentru fiecare grafic (`data/charts/`) |
| `engine/charts.py` | graficele, desenate ca SVG din date (coloane, linii, bare, cascadă, puncte, curba ciclului, seria față de media ei) |
| `engine/commons.py` | căutarea fotografiilor pe Wikimedia Commons, citirea licenței și registrul imaginilor |
| `engine/build_report.py` | construiește raportul și oprește construirea când ceva nu e în regulă |
| `engine/render.mjs` | tipărește PDF-ul, salvează fiecare pagină ca imagine și verifică așezarea |
| `template/` | `report.css` (stilurile raportului, peste cele ale newsletterului), `components.html.j2` (piesele comune), `pages/*.html.j2` (cele șapte tipuri de pagină) |
| `editions/<ediție>/` | tot ce ține de o industrie: configurația, textele, registrele, datele, fotografiile, PDF-ul |

Fișierele unei ediții:

- `industry.json` — configurația: industria, geografia, data de referință, seriile, companiile, fondurile folosite ca aproximare, parametrii analizei.
- `sector.json` — clasificarea (calea GICS cu ramurile vecine, codurile NAICS / NACE / ISIC) și industriile legate.
- `content.<limbă>.json` — textele celor șapte pagini. Orice cifră se scrie ca `{nume}`.
- `kpis.json` — registrul cifrelor: ce este fiecare `{nume}`, de unde vine, cum se scrie.
- `sources.json` — registrul surselor. `sources.md` e forma lui citibilă (surse pe pagini, imagini și licențe), scrisă la fiecare construire.
- `images.json` + `images/` — registrul imaginilor: sursa, autorul, licența, dacă permite folosirea comercială.
- `data/` — datele descărcate, fișierele-sursă, `manual.json` (cifre citite de mână la sursă, fiecare cu sursa și data ei), `calc.json`, `charts/`.

## Cum se face o ediție nouă

1. Se copiază o ediție ca model și se schimbă `industry.json` (industria, geografia, data de referință, seriile, companiile) și `sector.json`.
2. `python3 industry-research/engine/fetch_data.py industry-research/editions/<ediție>`; seriile oficiale care nu se pot descărca automat se pun în `data/` ca fișier-sursă.
3. Research: cifrele citite de mână intră în `data/manual.json`, cu sursa și data; sursele în `sources.json`.
4. Fotografii: `engine/commons.py search …`, apoi `add <ediție> <cheie> "File:…"`. Sunt acceptate doar licențele care permit folosirea comercială.
5. `python3 industry-research/engine/calc.py industry-research/editions/<ediție>`.
6. Se scriu `kpis.json` și `content.en.json` (alegere editorială, nu comprimare: research-ul e mai larg decât raportul).
7. `python3 industry-research/engine/build_report.py industry-research/editions/<ediție> en`.
8. Se privește fiecare pagină din `build/pages/` și se repară ce nu arată bine; după fiecare schimbare, din nou. Un PDF generat fără erori nu înseamnă raport terminat.

Construirea se oprește singură când: o cifră nu e în registru, o sursă sau o imagine nu e înregistrată, o imagine nu permite folosirea comercială, o pagină se revarsă, un text e tăiat, raportul are mai mult de 7 pagini, apar mai mult de 6 mărimi de literă sau 3 grosimi. La sfârșit scrie numărul de cuvinte, timpul de citire și cât din suprafață ocupă fotografiile, graficele și textul.

Nimic despre o anumită industrie nu e scris în `engine/` sau în `template/`.

## Ediții

| Ediție | Stare |
|---|---|
| `residential-construction-us-2026-12` | Residential Construction, Statele Unite, date la 18 dec. 2026. Engleză. 7 pagini. Nearătată încă public; așteaptă părerea lui Robert. |
| `semiconductors-global-2026-12` | Începută înainte ca Robert să dea ordinea industriilor. Doar configurația și datele; fără texte, fără raport. Nu a fost rulată cu forma actuală a calculelor. |

Ordinea industriilor, dată de Robert: 1. Residential Construction · 2. Freight Transportation & Trucking · 3. Chemicals · 4. Industrial Machinery · 5. Oilfield Services · 6. Consumer Finance · 7. Medical Devices.

Versiunea în română a unei ediții = un fișier `content.ro.json` lângă cel în engleză; restul rămâne același.
