# econobeats-newsletter

Ediția de luni a newsletterului **EconoBeats — Market Outlook**: o pagină A4, în engleză și în română.

Al doilea produs: **Market Update**, raportul de urgență de la mijlocul săptămânii, scris doar când un eveniment semnificativ cere un răspuns înainte de luni (`WORKFLOW.md`, pasul 10; jurnalul deciziilor: [`updates/LOG.md`](updates/LOG.md)).

Al treilea produs, în lucru: **Thematic Report**, un raport pe 4–5 pagini despre o temă macro de investiții, cu fotografii și grafice (regulile: [`thematic/SPEC.md`](thematic/SPEC.md); prima variantă, despre cupru: `thematic/editions/copper-2026-12/`).

- Cum se lucrează, pas cu pas: [`WORKFLOW.md`](WORKFLOW.md)
- Ce s-a schimbat în proces și de ce: [`CHANGELOG.md`](CHANGELOG.md)
- Feedback primit, pe ediții: [`feedback.md`](feedback.md)

## Structură

| Loc | Ce conține |
|---|---|
| `editions/<data>/content.<limbă>.json` | textele ediției; cifrele de piață apar ca `{nume}` și se calculează la construire |
| `editions/<data>/data/` | datele descărcate (închideri zilnice, date la 30 de minute, randamente oficiale), `numbers.json` și `sentiment.json` (sondajul AAII al săptămânii, copiat de mână, cu sursa) |
| `editions/<data>/sources.md` | ora-limită, sursa fiecărei cifre, temele comparate, textul temei așa cum a fost publicat |
| `editions/<data>/market-outlook-<data>-<limbă>.pdf` | documentul final |
| `updates/<data trimiterii>/` | un Market Update: aceleași fișiere ca o ediție (`content.<limbă>.json`, `data/`, `sources.md`, `market-update-<data>-<limbă>.pdf`); `updates/2026-12-22/` e exemplul, netrimis |
| `updates/LOG.md` | de fiecare dată când s-a deschis poarta A: ce a declanșat-o, cele trei răspunsuri ale porții B, decizia |
| `sentiment/econobeats-sentiment-index-istoric.html` | istoricul zilnic al indicelui de sentiment din dec. 2005, cu S&P 500 dedesubt și tabele pe ani; pagină de lucru pentru editor, nu se publică; o reface `scripts/sentiment_history.py` |
| `template/` | șabloanele paginilor (`edition.html.j2` pentru ediția de luni, `update.html.j2` pentru Market Update) și stilurile comune (`edition.css`) |
| `brand/` | sigla și fontul Geist, copiate din repo-ul platformei |
| `scripts/` | descărcarea datelor, calculele, construirea paginii |

## Comenzi

```bash
python3 scripts/fetch_data.py editions/2026-12-21
```

```bash
python3 scripts/week_numbers.py editions/2026-12-21 --write
```

```bash
python3 scripts/sentiment_data.py
```

```bash
python3 scripts/sentiment_index.py editions/2026-12-21
python3 scripts/rally_study.py editions/2026-12-21        # doar când tema ediției folosește numărătoarea (R26)
python3 scripts/santa_study.py editions/2026-12-28        # la fel: fereastra de sfârșit de an, din 1950 (ediția din 28 dec.)
python3 scripts/sentiment_history.py editions/2026-12-28  # opțional: reface pagina cu istoricul indicelui de sentiment (sentiment/)
```

```bash
python3 scripts/build.py editions/2026-12-21
```

Market Update (doar când cele două porți din `WORKFLOW.md`, pasul 10, sunt trecute):

```bash
python3 scripts/fetch_data.py updates/2026-12-22
```

```bash
python3 scripts/update_check.py updates/2026-12-22            # poarta A și tabelul zilei; cu --write scrie data/numbers.json
```

```bash
python3 scripts/build.py updates/2026-12-22
```

```bash
python3 scripts/update_check.py --history                     # de câte ori ar fi pornit fiecare declanșator din 2003
```

Construirea se oprește dacă pagina nu încape pe un A4, dacă un text iese din caseta lui, dacă fontul nu s-a încărcat, dacă ediția are peste 540 de cuvinte sau dacă pe pagină apar mai mult de cinci mărimi de literă ori trei grosimi (`scripts/render.mjs`).

Are nevoie de Python 3 cu `jinja2` și `pypdf` și de Node cu Playwright (Chromium).
