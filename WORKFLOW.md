# Market Outlook: cum se face o ediție

Ediția apare luni. Cititorul trebuie să afle, în cel mult cinci minute și fără cunoștințe de specialitate, ce a mișcat piețele săptămâna trecută, ce urmărește în săptămâna care începe și ce rezultat ar putea schimba așteptările investitorilor. Se livrează doar documentul final (PDF, o pagină A4, în engleză și în română); notele de lucru rămân în `editions/<data>/sources.md`.

Regulile marcate cu **[R1]**, **[R2]**… au fost adăugate după feedback; motivul și criteriul de reușită sunt în `CHANGELOG.md`.

## 1. Research

- Se pornește de la prețuri și de la calendar, nu de la știri: `scripts/fetch_data.py` descarcă închiderile, datele la 30 de minute și randamentele oficiale; `scripts/week_numbers.py` calculează variațiile.
- Pentru fiecare eveniment relevant se notează: data și ora, sursa, așteptarea, valoarea publicată, reacția.
- Datele și deciziile se iau din sursa primară (banca centrală, institutul de statistică, comunicatul companiei). Presa se folosește pentru context și pentru consens.
- Se fixează o oră-limită a cercetării și se scrie în `sources.md`. Nimic apărut după ea nu intră în ediție. Pe pagină apare doar data până la care sunt prețurile.
- Mișcarea de vineri nu se explică prin știri apărute în weekend.
- **[R16]** După ce faptele sunt strânse, se citesc trei până la cinci newslettere și previzualizări de piață ale săptămânii (de felul „de ce contează / în cifre / ce urmărești”), ca listă de control, nu ca sursă: cu ce au deschis, ce cifre dau pentru ce urmează (consensul analiștilor, estimarea companiei, mișcarea dedusă din prețurile opțiunilor), ce fapt lipsește din notițele noastre. Orice fapt preluat de acolo se verifică la sursa lui și intră în `sources.md` cu starea verificării; ce are o singură sursă secundară se notează ca atare.
- **[R14]** Indicatorul de sentiment al investitorilor are un loc fix în fiecare ediție. **[R22]** Indicatorul e al nostru: Indicele de sentiment EconoBeats (`scripts/sentiment_index.py`, vezi pasul 3). Sondajul săptămânal AAII rămâne ca termen de comparație în text: ce spun investitorii, lângă ce fac (investitori individuali din SUA; apare joia, pentru săptămâna încheiată miercuri). Cifrele se copiază din tabelul AAII în `editions/<data>/data/sentiment.json`, cu sursa, săptămâna dinainte, cifra de acum patru săptămâni și media istorică. Se notează până în ce zi s-au strâns răspunsurile: ce s-a întâmplat după acea zi nu e în sondaj.

## 2. Alegerea subiectelor

- **Market Pulse**: una sau două evoluții importante, pentru care există suficiente dovezi.
- **Theme of the Week**: se compară trei până la cinci teme pe patru întrebări (de ce săptămâna aceasta; ce așteaptă deja investitorii; ce ar putea surprinde; ce active ar reacționa și de ce). Se alege una și se formulează ca întrebare care poate fi verificată. Comparația se păstrează în `sources.md`. **[R13]** Pe pagină, cardul temei conține raționamentul care susține ideea ediției și graficele din stânga, nu prezentarea evenimentelor care urmează; acestea stau, pe scurt, în ultimul card de sticlă.

## 3. Prelucrarea datelor

- Variațiile se calculează între închideri comparabile (vineri față de vinerea dinainte), de către script, nu de mână.
- Se țin separat: valoarea publicată, consensul dinainte, valoarea precedentă, revizuirile.
- Consensul economiștilor nu e același lucru cu așteptările deduse din prețuri; în text se spune care dintre ele e.
- Un grafic apare doar dacă răspunde la o întrebare concretă și are perioadă, unitate și sursă. Niciodată două axe pe același grafic.
- **[R8]** Randamentele se citesc din grafic și din text, nu din carduri (**[R11]**). **[R21]** Un singur grafic pe ediție, același în fiecare ediție, în „Market Pulse”: seria de timp a indicelui S&P 500 (**[R20]**). Închiderile zilnice din ultimele șase luni, o linie albastră, cu ultimul maxim și prețul curent (ultima închidere) numite pe grafic și cu ultima săptămână în portocaliu (legenda spune ce e portocaliu); lunile jos, fără grilă și fără axă verticală. Fără graficul cu variațiile companiilor: cifrele lor pe săptămână se spun în argumentul care vorbește despre ele.
- **[R21]** Imediat sub grafic stă explicația mișcării care se vede pe el, în cel mult două paragrafe scurte, în ordinea de pe grafic: ce a dus indicele de la maxim la minim (cu data și distanța față de maxim) și ce s-a întâmplat în ultima săptămână (cu cifra zilei care a contat). **[R22]** Fără etichete în fața paragrafelor: nici lunile, nici „Lectura noastră”. Legătura pe care o facem noi între cele două mișcări se spune într-o propoziție, la finalul explicației, formulată ca judecată, nu ca fapt relatat. Cauzele mișcărilor mai vechi de săptămâna ediției se iau din relatările agențiilor din ziua respectivă și intră în `sources.md`; când relatările dau mai multe cauze, pagina o numește pe cea principală, iar celelalte se notează în `sources.md`.
- **[R22]** Indicele de sentiment EconoBeats (versiunea 1) măsoară ce fac investitorii cu banii, de la 0 (teamă) la 100 (euforie). Cinci măsuri de piață, niciuna sondaj: S&P 500 față de media lui pe 125 de zile (trend); VIX (prețul protecției, inversat); câte din cele 11 sectoare sunt peste media lor pe 50 de zile; S&P 500 minus obligațiunile de stat lungi (TLT) pe 20 de zile (refugiu); obligațiunile cu risc (HYG) minus cele de stat (IEF) pe 20 de zile (credit). Fiecare măsură se compară cu ultimii ei trei ani (756 de zile de tranzacționare): scorul ei e procentul zilelor în care a stat mai jos. Indicele e media simplă a celor cinci scoruri; nimic nu e ponderat sau ajustat, iar citirea unei zile folosește doar date până în ziua aceea. Stări: sub 25 teamă, 25–50 prudență, 50–75 optimism, de la 75 euforie. Se rulează după `week_numbers.py`; scrie `data/sentiment_index.json` (citirea, cele cinci scoruri, valorile din spatele lor, acum o săptămână, acum o lună, minimul și maximul pe șase luni, istoricul zilnic). Metoda se schimbă doar cu număr nou de versiune și cu intrare în `CHANGELOG.md`; o citire veche nu se recalculează cu metoda nouă fără să se spună.
- **[R22]** Pe pagină: scorul mare cu „din 100”, eticheta stării (forma etichetei din platformă), citirea de acum o săptămână, o scară cu cele patru stări numite (punct portocaliu = acum, inel = acum o săptămână) și cele cinci măsuri, fiecare ca punct pe propria scară. Legenda spune data, ce măsoară, cu ce se compară și că nu e o prognoză. Indicele descrie poziționarea; nu se prezintă ca semnal de cumpărare sau de vânzare.
- **[R3]** Cifrele de piață din text se scriu ca `{nume}` în `content.<limbă>.json` și se completează la construire din `numbers.json` (`figures()` în `scripts/build.py`).

## 4. Analiza

- Lanțul: informație nouă → așteptare schimbată → mecanism de transmitere → reacție observată.
- Se verifică momentul (datele la 30 de minute) și ce au făcut celelalte active. Se testează cel puțin o cauză alternativă.
- Dacă atribuirea nu se poate face, pagina spune doar ce se poate susține (ordinea evenimentelor, cine a scăzut și cu cât), fără să numească o cauză. Rezerva și motivul ei se notează în `sources.md`, nu într-o casetă pe pagină.
- Tema: scenariul de bază și fiecare surpriză cu declanșatorul, așteptarea care s-ar schimba, activul și mecanismul. Se spune ce ar contrazice teza. Fără probabilități inventate.
- **[R4]** O afirmație de tipul „piața se aștepta deja” rămâne în text doar cu un indicator observabil lângă ea (de exemplu dobânda dedusă din contractele futures, cu data); altfel se reformulează sau se scoate.
- **[R12]** Analiza se încheie cu implicația: ce înseamnă faptele pentru piețe și ce înseamnă pentru investitor. Două paragrafe scurte, sprijinite pe cifre din ediție, fără recomandări (se spune ce se schimbă pentru cititor, nu ce să facă).
- **[R13]** Raționamentul din cardul temei: cel mult trei argumente, fiecare cu afirmația în față și dovada după ea (o cifră calculată din date sau un fapt cu sursă). O interpretare se formulează ca judecată a noastră și se notează ca interpretare în `sources.md`; eticheta „Lectura noastră” nu se pune pe pagină (**[R22]**). **[R16]** „Pentru piețe” spune ce urmează și ce rezultat ar schimba așteptările și se încheie cu ce ar contrazice ideea ediției („Ne înșelăm dacă…”).
- **[R14]** Sub indicatorul de sentiment se scrie legătura cu partea economică. Nu legătura evidentă (acțiunile scad, pesimismul crește), ci ce adaugă citirea: cât s-a mișcat indicele într-o săptămână și unde se desparte de sondaj (**[R22]**); despre sondaj: ce spune despre frica de dobânzi, de inflație sau de recesiune, ce s-a schimbat în ultimele săptămâni față de datele economice, ce nu putea să prindă din cauza zilei în care s-a încheiat.

## 5. Redactarea

- Market Pulse începe cu schimbarea cea mai importantă și cu motivul pentru care contează. Tema începe cu întrebarea și se încheie cu un reper practic: ce urmărești, când și cum citești rezultatul.
- Faptele se despart de interpretare; scenariile sunt condiționale. Fără recomandări de investiții.
- **[R2]** Ediția se citește în cinci minute și se înțelege fără dicționar:
  - cel mult 475 de cuvinte de citit (fără nota de subsol); construirea se oprește peste această limită (**[R21]**: explicația de sub grafic a luat locul unui grafic; 450 la R16, 400 la R7, 850 la început);
  - **[R16]** fiecare bloc aduce cel puțin un fapt nou, cu cifră și sursă, pe care cititorul nu îl avea din titlu. Un fapt apare o singură dată pe pagină: în cardul de sticlă, în grafic sau în text. Cuvintele câștigate din repetări se dau faptelor noi, nu explicațiilor;
  - afirmații clare, la indicativ: cine, ce a făcut, cu cât. Fără expresii, fără metafore, fără propoziții care doar pregătesc ideea;
  - fără explicații despre cum au fost calculate cifrele („închiderea de vineri față de…”): acelea stau în `sources.md`;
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
- **[R1]** Aspect de broșură, comercial: copertă neagră cu titlul mare și o propoziție, sub ea cardurile de sticlă; pe pagina albă, în stânga, „Market Pulse” (graficul S&P 500 și explicația de sub el) și sentimentul investitorilor; în dreapta, tema într-un card negru (raționamentul, apoi „Ce înseamnă”); jos, un subsol mic.
- **[R10]** Subsolul nu cere abonarea: cine primește ediția e deja abonat. Trimite spre platformă, într-o singură propoziție: acolo se publică indicatorii de monitorizare și rapoartele concrete cu oportunități de investiții. Butonul poartă textul de pe site („Explore the platform” / „Explorează platforma”). Subsolul rămâne mic: propoziția, butonul și nota pe un rând.
- **[R7]** Pagina e simplă. Limitele se verifică la construire acolo unde se pot număra:
  - un singur font, Geist (fontul site-ului și al platformei), în trei grosimi: 300 titluri și cifre, 400 text, 600 accent. Fără majuscule spațiate;
  - cinci mărimi de literă pe toată pagina, cu tot cu textul graficului (construirea se oprește la a șasea);
  - patru culori: negru, alb, albastrul siglei și un portocaliu neon de accent, `#FF6A00` (**[R9]**; mai aprins decât `#F5871E` al platformei, la cererea editorului), cu o lumină discretă în jurul titlului portocaliu și al butonului de pe fondul negru. Griurile sunt doar tonuri de text;
  - două feluri de carduri: de sticlă pe copertă, negru pe pagina albă. Niciun card de altă culoare;
  - fără linii între blocuri, fără numerotarea ideilor: blocurile se despart prin spațiu;
  - **[R11]** cel mult trei carduri de sticlă, câte unul pentru fiecare temă discutată în ediție: numele temei și o propoziție sau două. Fără cifre de randament în ele. **[R18]** Fără eticheta „Săptămâna trecută” / „Săptămâna aceasta”: timpul verbului spune când. Cardul despre ce urmează spune ce se așteaptă (consensul); ce rezultat ar schimba așteptările stă în „Ce înseamnă” (**[R16]**);
  - cardurile sunt de sticlă lichidă, transparente: prin ele se văd lumina albastră și rețeaua copertei; doar marginea prinde lumină. Marginea se face cu chenar și umbre interioare, nu cu mască (masca dispare la tipărirea în PDF);
  - lumina albastră: colțul din dreapta sus al copertei, în spatele cardurilor de sticlă, apoi, pe cardul negru, de la mijlocul marginii stângi în jos și mai departe în subsol. Nimic în colțurile de sus ale cardului negru (**[R19]**);
  - **[R15]** numele secțiunilor stau într-o capsulă mică: neagră pe pagina albă, de sticlă pe cardul negru. Fără liniuța portocalie din fața titlurilor. Începuturile de paragraf din cardul negru sunt portocalii;
  - **[R17]** margini înguste, ca să rămână loc pentru conținut: 9 mm la stânga și la dreapta, 6 mm între coloane, 4,5 mm între cardurile de sticlă și pagina albă. Lățimea coloanei (93 mm) e scrisă și în `scripts/build.py` (`COL_MM`), ca textul graficelor să iasă la mărimea textului paginii; cele două se schimbă împreună;
  - date calendaristice: ziua din săptămână pentru ce urmează, cel mult patru momente pe toată pagina. Fără calendar separat;
  - sursele pe un singur rând, în nota de jos: doar numele lor. Lista completă e în `sources.md`.
- Identitatea vine doar din ce există deja: fontul Geist, sigla albă din `brand/`, negrul platformei cu lumina albastră și rețeaua fină, albastrul platformei (valorile și locul din care au fost luate sunt notate la începutul `template/edition.css`). Singura abatere e portocaliul neon, hotărât de editor (R9). Altfel nu se inventează fonturi, culori sau variante ale siglei.
- Direcția unei variații se arată prin semn, nu doar prin culoare. Prețurile au data lor în nota de jos.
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
