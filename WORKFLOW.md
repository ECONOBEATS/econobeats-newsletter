# Market Outlook: cum se face o ediție

Ediția apare luni. Cititorul trebuie să afle, în cel mult cinci minute și fără cunoștințe de specialitate, ce a mișcat piețele săptămâna trecută, ce urmărește în săptămâna care începe și ce rezultat ar putea schimba așteptările investitorilor. Se livrează doar documentul final (PDF, o pagină A4, în engleză și în română); notele de lucru rămân în `editions/<data>/sources.md`.

Regulile marcate cu **[R1]**, **[R2]**… au fost adăugate după feedback; motivul și criteriul de reușită sunt în `CHANGELOG.md`.

## 1. Research

- Se pornește de la prețuri și de la calendar, nu de la știri: `scripts/fetch_data.py` descarcă închiderile, datele la 30 de minute și randamentele oficiale; `scripts/week_numbers.py` calculează variațiile.
- Pentru fiecare eveniment relevant se notează: data și ora, sursa, așteptarea, valoarea publicată, reacția.
- Datele și deciziile se iau din sursa primară (banca centrală, institutul de statistică, comunicatul companiei). Presa se folosește pentru context și pentru consens.
- Se fixează o oră-limită a cercetării și se scrie în document. Nimic apărut după ea nu intră în ediție.
- Mișcarea de vineri nu se explică prin știri apărute în weekend.

## 2. Alegerea subiectelor

- **Market Pulse**: una sau două evoluții importante, pentru care există suficiente dovezi.
- **Theme of the Week**: se compară trei până la cinci teme pe patru întrebări (de ce săptămâna aceasta; ce așteaptă deja investitorii; ce ar putea surprinde; ce active ar reacționa și de ce). Se alege una și se formulează ca întrebare care poate fi verificată. Comparația se păstrează în `sources.md`.

## 3. Prelucrarea datelor

- Variațiile se calculează între închideri comparabile (vineri față de vinerea dinainte), de către script, nu de mână.
- Se țin separat: valoarea publicată, consensul dinainte, valoarea precedentă, revizuirile.
- Consensul economiștilor nu e același lucru cu așteptările deduse din prețuri; în text se spune care dintre ele e.
- Un grafic apare doar dacă răspunde la o întrebare concretă și are perioadă, unitate și sursă. Niciodată două axe pe același grafic: două panouri, unul sub altul.
- **[R3]** Cifrele de piață din text se scriu ca `{nume}` în `content.<limbă>.json` și se completează la construire din `numbers.json` (`figures()` în `scripts/build.py`).

## 4. Analiza

- Lanțul: informație nouă → așteptare schimbată → mecanism de transmitere → reacție observată.
- Se verifică momentul (datele la 30 de minute) și ce au făcut celelalte active. Se testează cel puțin o cauză alternativă.
- Dacă atribuirea nu se poate face, se spune (caseta „Ce nu putem spune sigur”).
- Tema: scenariul de bază și fiecare surpriză cu declanșatorul, așteptarea care s-ar schimba, activul și mecanismul. Se spune ce ar contrazice teza. Fără probabilități inventate.
- **[R4]** O afirmație de tipul „piața se aștepta deja” rămâne în text doar cu un indicator observabil lângă ea (de exemplu dobânda dedusă din contractele futures, cu data); altfel se reformulează sau se scoate.

## 5. Redactarea

- Market Pulse începe cu schimbarea cea mai importantă și cu motivul pentru care contează. Tema începe cu întrebarea și se încheie cu un reper practic: ce urmărești, când și cum citești rezultatul.
- Faptele se despart de interpretare; scenariile sunt condiționale. Fără recomandări de investiții.
- **[R2]** Ediția se citește în cinci minute și se înțelege fără dicționar:
  - cel mult 850 de cuvinte de citit (fără nota de subsol); construirea se oprește peste această limită;
  - un termen tehnic apare doar dacă e necesar și se explică pe loc, în câteva cuvinte („randamentul”, „marja brută”, „prețurile futures”);
  - fără abrevieri de specialitate (RPO, capex, pb în text, m/m);
  - fiecare bloc are o singură idee; ce nu ajută cititorul să răspundă la una dintre cele trei întrebări ale ediției se scoate.
- Româna se scrie cum ar scrie-o un analist român, nu ca traducere cuvânt cu cuvânt. Numele secțiunilor rămân în engleză.

## 6. Verificarea

- Fiecare cifră importantă se verifică din nou la sursa originală; variațiile se recalculează din datele salvate.
- Se verifică datele și orele (fusul orar scris lângă oră). **[R5]** O oră care nu a putut fi confirmată din sursa oficială nu se publică; rămâne doar ziua.
- Textul se compară cu graficul și cu rândul de cifre de sus.
- Ce nu a putut fi verificat se trece în `sources.md`, nu în ediție.

## 7. Producția documentului

- O pagină A4, din șablonul `template/` (`python3 scripts/build.py editions/<data>`).
- **[R1]** Aspect de broșură, comercial: copertă închisă cu titlul mare și propoziția-cheie, rândul de cifre, „Market Pulse” în trei cifre mari, tema ca întrebare într-o casetă, fișe pentru companii, scenarii numerotate, caseta „Ce urmărești”, calendarul săptămânii și, jos, îndemnul la abonare cu textele de pe site.
- Identitatea vine doar din ce există deja: fontul Geist, sigla albă din `brand/`, negrul platformei cu lumina albastră și rețeaua fină, bleumarinul siglei, albastrul și portocaliul de pe coperțile rapoartelor (sursele sunt notate la începutul `template/edition.css`). Nu se inventează fonturi, culori sau variante ale siglei.
- Direcția unei variații se arată prin semn și săgeată, nu doar prin culoare. Fiecare cifră are data la care se referă.
- Înainte de livrare se deschide previzualizarea (`editions/<data>/build/*.png`) și PDF-ul și se verifică ochiometric ambele limbi: diacritice, suprapuneri, etichetele graficului.
- **[R6]** Un script nu poartă numele unui modul standard Python (de exemplu `numbers.py`).

## 8. Feedback și îmbunătățirea procesului

După publicare și înainte de ediția următoare:

1. Se adună feedbackul în `feedback.md`, separat: editor, cititori, cifre de audiență. Dacă nu există feedback extern, se scrie asta; evaluarea proprie nu se prezintă drept părerea cititorilor.
2. Se evaluează ediția și, mai târziu, se compară ce s-a întâmplat cu scenariile **așa cum au fost publicate** (secțiunea din `sources.md`), fără a le rescrie.
3. Fiecare observație devine o corectură concretă, cu pasul din acest document care răspunde de ea.
4. Schimbările justificate se fac aici și în promptul, scriptul sau șablonul afectat; motivul și criteriul de reușită se notează în `CHANGELOG.md`.
5. La ediția următoare se verifică dacă schimbarea a funcționat și se notează rezultatul în `CHANGELOG.md`.
6. Observațiile cu dovezi insuficiente rămân în `feedback.md`, fără să devină regulă.
