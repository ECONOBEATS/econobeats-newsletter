# Thematic Report: regulile tipului

Al treilea produs din acest repo, după Market Outlook (o pagină, luni) și Market Update (o pagină, la nevoie): un raport despre **o temă macro de investiții**, pe 4–5 pagini A4, în română și engleză, cu fotografii și grafice. Prima variantă: cuprul (`editions/copper-2026-12/`), cerută de Robert pe 28 dec. 2026: „în același stil, dar să aibă 4–5 pagini și îmbogățește-l vizual integrând imagini […] vreau să dezvoltăm un tip de raport pentru tematice”.

Regulile de mai jos sunt alegerile primei variante. Niciuna nu a fost încă văzută de Robert; ce confirmă sau respinge se trece în `feedback.md`.

## Ce este o temă

O întrebare la care un investitor nu găsește răspunsul într-o știre: de ce contează, cine cere, cine oferă, ce a făcut prețul, ce credem. Tema are o teză care se poate dovedi greșită, nu o descriere a unui sector.

## Structura (cinci pagini)

1. **Coperta.** Fotografie pe mai mult de jumătate de pagină, titlul-teză (partea a doua în portocaliu), trei cifre în fișe de sticlă, „Pe scurt” (ce s-a întâmplat, de ce, ce credem), graficul prețului, cuprinsul.
2. **Cererea.** Cine folosește și de ce crește; ce e supraestimat.
3. **Oferta.** De ce nu poate răspunde repede; ce contrazice povestea lipsei.
4. **Prețul.** Ce a mișcat de fapt prețul; numărătoarea noastră; „Bulls vs Bears”.
5. **Ce credem.** Ce a urmat în trecut în situații la fel, poziția („Credem că…”, „Ne înșelăm dacă…” cu prag și dată), cum se vede tema pe piață, ce urmărim, sursele.

Patru pagini sunt permise când tema nu are material pentru cinci; `build.py` refuză altceva decât 4 sau 5.

## Text

- Româna se scrie întâi, direct; engleza după.
- Cel mult 1.700 de cuvinte (în jur de 7 minute). Pe pagină, graficul sau fotografia vine înaintea textului.
- Fiecare pagină are un titlu care e o afirmație, nu o etichetă.
- Un mecanism se explică o singură dată, în cuvinte simple (aici: taxa topitoriilor).
- O cifră apare o singură dată pe pagină: fie în text, fie în rândul de cifre mari.
- Estimările altora poartă numele instituției. Poziția noastră e una singură, cu o condiție care se poate verifica.
- Fără recomandări: secțiunea „Cum se vede tema pe piață” descrie, nu îndeamnă.
- Stilul de cifre EconoBeats: „USD 14.850 pe tonă”, fără „$”.

## Fotografii

- Doar imagini reale cu licență care permite folosirea comercială: domeniu public (NASA) sau Creative Commons BY / BY-SA / CC0. Fără imagini generate și fără fotografii de arhivă generice.
- Fiecare imagine intră în `images.json` cu sursa, autorul și licența, citite din pagina fișierului (`scripts/commons.py`, `scripts/nasa.py`). `build.py` se oprește dacă o imagine lipsește din registru sau dacă autorul nu e numit pe ultima pagină.
- Fotografia arată tema (mina, camioanele, rețeaua văzută noaptea), nu o ilustrează metaforic.
- Peste fotografie stau aceeași lumină albastră și aceeași rețea fină ca în Market Outlook, ca pagina să rămână a aceleiași familii.
- Creditele stau o singură dată, la sfârșitul ultimei pagini. La licențele BY-SA se spune că imaginea a fost decupată și întunecată.

## Grafice

- Desenate din date de cod (`scripts/charts.py`), niciodată imagini.
- Titlu scurt, unitatea dedesubt, ultima valoare la capătul liniei, o propoziție de concluzie, sursa mică.
- O culoare, un înțeles: albastru = tema, gri = context și trecut, negru = bursa, portocaliu = acum.
- O medie pomenită în text e trasă pe grafic.
- Două măsuri cu scări diferite nu stau pe aceeași axă: se aduc la aceeași bază (100) sau în două grafice.

## Verificări automate (`scripts/render.mjs`)

Fontul Geist încărcat; fiecare pagină exact A4; blocurile nu depășesc pagina și nu lasă gol mare; nimic tăiat; cel mult cinci mărimi de font și trei grosimi; limita de cuvinte. Orice abatere oprește construirea.

## Fișiere și comenzi

| Loc | Ce conține |
|---|---|
| `editions/<temă>/edition.json` | tema, data, seriile de descărcat, modulul temei, decupări de imagini |
| `editions/<temă>/content.<limbă>.json` | paginile, ca blocuri; cifrele calculate apar ca `{nume}` |
| `editions/<temă>/data/` | datele descărcate și `study.json` (numărătorile noastre) |
| `editions/<temă>/images/`, `images.json` | fotografiile și registrul lor |
| `editions/<temă>/sources.md` | ora-limită, sursa fiecărei cifre, ce e verificat și ce nu |
| `scripts/<temă>_study.py`, `scripts/<temă>_report.py` | numărătorile și graficele temei |
| `template/` | pagina (`report.html.j2`) și stilurile (`report.css`) |

```bash
python3 thematic/scripts/fetch.py thematic/editions/copper-2026-12
```

```bash
python3 thematic/scripts/copper_study.py thematic/editions/copper-2026-12
```

```bash
python3 thematic/scripts/build.py thematic/editions/copper-2026-12 ro en
```

## O temă nouă

Se copiază `edition.json`, se scriu `<temă>_study.py` (ce numărăm) și `<temă>_report.py` (cifrele și graficele), apoi textele. Șablonul, stilurile, `charts.py`, `build.py` și verificările rămân aceleași.
