# econobeats-newsletter

Ediția de luni a newsletterului **EconoBeats — Market Outlook**: o pagină A4, în engleză și în română.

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
| `template/` | șablonul paginii (`edition.html.j2`, `edition.css`) |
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
```

```bash
python3 scripts/build.py editions/2026-12-21
```

Construirea se oprește dacă pagina nu încape pe un A4, dacă un text iese din caseta lui, dacă fontul nu s-a încărcat, dacă ediția are peste 540 de cuvinte sau dacă pe pagină apar mai mult de cinci mărimi de literă ori trei grosimi (`scripts/render.mjs`).

Are nevoie de Python 3 cu `jinja2` și `pypdf` și de Node cu Playwright (Chromium).
