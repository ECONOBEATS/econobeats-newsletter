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
- **[R14]** Indicatorul de sentiment al investitorilor are un loc fix în fiecare ediție. **[R22]** Indicatorul e al nostru: EconoBeats Sentiment Index (pasul 3). Înainte de fiecare ediție: `python3 scripts/sentiment_data.py` (prețurile de la Yahoo Finance și pozițiile CFTC), apoi tabelul săptămânal AAII, adus la zi de mână în `data/sentiment/aaii.csv` (site-ul AAII refuză cererile automate; fișierul oficial e `aaii.com/files/surveys/sentiment.xls`), apoi `python3 scripts/sentiment_index.py editions/<data>`. Se notează până în ce zi merge fiecare sursă: pozițiile CFTC sunt de marți, sondajul AAII de miercuri; ce s-a întâmplat după acele zile nu e în ele.

## 2. Alegerea subiectelor

- **Market Pulse**: una sau două evoluții importante, pentru care există suficiente dovezi.
- **Theme of the Week**: se compară trei până la cinci teme pe patru întrebări (de ce săptămâna aceasta; ce așteaptă deja investitorii; ce ar putea surprinde; ce active ar reacționa și de ce). Se alege una și se formulează ca întrebare care poate fi verificată. Comparația se păstrează în `sources.md`. **[R13]** Pe pagină, cardul temei conține raționamentul care susține ideea ediției și graficele din stânga, nu prezentarea evenimentelor care urmează; acestea stau, pe scurt, în ultimul card de sticlă.

## 3. Prelucrarea datelor

- Variațiile se calculează între închideri comparabile (vineri față de vinerea dinainte), de către script, nu de mână.
- Se țin separat: valoarea publicată, consensul dinainte, valoarea precedentă, revizuirile.
- Consensul economiștilor nu e același lucru cu așteptările deduse din prețuri; în text se spune care dintre ele e.
- Un grafic apare doar dacă răspunde la o întrebare concretă și are perioadă, unitate și sursă. Niciodată două axe pe același grafic.
- **[R8]** Randamentele se citesc din grafic și din text, nu din carduri (**[R11]**). **[R21]** Un singur grafic pe ediție, același în fiecare ediție, în „Market Pulse”: seria de timp a indicelui S&P 500 (**[R20]**). Închiderile zilnice din ultimele șase luni, o linie albastră, cu ultimul maxim și prețul curent (ultima închidere) numite pe grafic și cu ultima săptămână în portocaliu; lunile jos, fără grilă și fără axă verticală. Fără graficul cu variațiile companiilor: cifrele lor pe săptămână se spun în argumentul care vorbește despre ele.
- **[R21]** Imediat sub grafic stă explicația mișcării care se vede pe el, în cel mult două paragrafe scurte, în ordinea de pe grafic: ce a dus indicele de la maxim la minim (cu data și distanța față de maxim) și ce s-a întâmplat în ultima săptămână (cu cifra zilei care a contat). **[R22]** Fără etichete în fața paragrafelor: nici lunile, nici „Lectura noastră”. Legătura pe care o facem noi între cele două mișcări se spune într-o propoziție, la finalul explicației, formulată ca judecată, nu ca fapt relatat. Cauzele mișcărilor mai vechi de săptămâna ediției se iau din relatările agențiilor din ziua respectivă și intră în `sources.md`; când relatările dau mai multe cauze, pagina o numește pe cea principală, iar celelalte se notează în `sources.md`.
- **[R22][R23]** EconoBeats Sentiment Index (versiunea 2), de la 0 (teamă) la 100 (euforie). Nouă măsuri în trei grupe cu pondere egală: ce fac investitorii (prețuri: S&P 500 față de media pe 125 de zile; câte fonduri sectoriale sunt peste media pe 50 de zile; acțiuni minus obligațiuni de stat lungi pe 20 de zile; obligațiuni cu risc minus cele de stat pe 20 de zile), ce plătesc pentru protecție (opțiuni: VIX; VIX față de VIX pe trei luni; SKEW) și ce dețin și ce spun (pozițiile nete ale administratorilor de active pe contractele E-mini S&P 500, din raportul CFTC; sondajul AAII, optimiști minus pesimiști). Fiecare măsură se compară cu ultimii ei cinci ani (1.260 de zile de tranzacționare): scorul e procentul zilelor în care a stat mai jos. Grupa e media măsurilor ei, indicele e media celor trei grupe. Nimic nu e ajustat după randamente, iar citirea unei zile folosește doar ce era publicat în ziua aceea. Stări: sub 25 teamă, 25–50 prudență, 50–75 optimism, de la 75 euforie. Scriptul salvează în `data/sentiment_index.json` citirea, grupele, măsurile, valorile din spatele lor, statisticile pe care le poate cita analiza și istoricul zilnic (din 2005). Metoda se schimbă doar cu număr nou de versiune și cu intrare în `CHANGELOG.md`.
- **[R23]** Pe pagină, indicele e o singură citire: scorul scris direct „33/100”, eticheta stării (forma etichetei din platformă) și o riglă de la teamă la euforie, cu cele patru stări numite și semnul citirii de azi înalt, portocaliu. Fără componente, fără valori anterioare (nici „acum o săptămână”), fără explicația metodei. Sub fiecare grafic stă doar sursa, la cea mai mică mărime de literă („Sursa: Yahoo Finance.”, „Sursa: EconoBeats.”); sursele datelor din spatele indicelui intră în nota de subsol.
- **[R3]** Cifrele de piață din text se scriu ca `{nume}` în `content.<limbă>.json` și se completează la construire din `numbers.json` (`figures()` în `scripts/build.py`).

## 4. Analiza

- Lanțul: informație nouă → așteptare schimbată → mecanism de transmitere → reacție observată.
- Se verifică momentul (datele la 30 de minute) și ce au făcut celelalte active. Se testează cel puțin o cauză alternativă.
- Dacă atribuirea nu se poate face, pagina spune doar ce se poate susține (ordinea evenimentelor, cine a scăzut și cu cât), fără să numească o cauză. Rezerva și motivul ei se notează în `sources.md`, nu într-o casetă pe pagină.
- Tema: scenariul de bază și fiecare surpriză cu declanșatorul, așteptarea care s-ar schimba, activul și mecanismul. Se spune ce ar contrazice teza. Fără probabilități inventate.
- **[R4]** O afirmație de tipul „piața se aștepta deja” rămâne în text doar cu un indicator observabil lângă ea (de exemplu dobânda dedusă din contractele futures, cu data); altfel se reformulează sau se scoate.
- **[R12]** Analiza se încheie cu implicația: ce înseamnă faptele pentru piețe și ce înseamnă pentru investitor. Două paragrafe scurte, sprijinite pe cifre din ediție, fără recomandări (se spune ce se schimbă pentru cititor, nu ce să facă).
- **[R13]** Raționamentul din cardul temei: cel mult trei argumente, fiecare cu afirmația în față și dovada după ea (o cifră calculată din date sau un fapt cu sursă). O interpretare se formulează ca judecată a noastră și se notează ca interpretare în `sources.md`; eticheta „Lectura noastră” nu se pune pe pagină (**[R22]**). **[R16]** „Pentru piețe” spune ce urmează și ce rezultat ar schimba așteptările și se încheie cu ce ar contrazice ideea ediției („Ne înșelăm dacă…”).
- **[R24]** Cardul temei are trei părți, în această ordine. (1) Sub întrebare, un paragraf scurt care spune cât cântărește tema în economie sau în piață, cu cel mult două cifre cu sursă și dată (la ediția despre AI: investițiile anunțate de cele patru mari companii și partea din creșterea economiei care vine din ele); când estimările diferă mult între surse, se alege una citită la sursă, iar intervalul celorlalte se notează în `sources.md`. (2) „Bulls vs Bears”: ce spun optimiștii și ce spun pesimiștii despre întrebarea temei, fiecare cu afirmația în față și cu una până la trei dovezi (cifre calculate din date sau fapte cu sursă); ia locul listei de argumente de la R13 și îi păstrează regulile. Cele două părți se scriu la fel de tare; niciuna nu e poziția noastră. (3) „Ce înseamnă” (R12, R16).
- **[R14][R23]** Sub indice se scrie o analiză a citirii, nu descrierea ei: ce e neobișnuit în ea (de regulă, unde se despart cele trei grupe: prețurile, costul protecției, pozițiile și sondajele), cât de rar s-a întâmplat și ce a urmat atunci. Cifrele se iau din `analysis` din `data/sentiment_index.json`, cu numărul de cazuri scris pe pagină („în 17 din 18 cazuri”), niciodată din memorie. Indicele nu arată încotro merge piața (randamentele de după citirile joase și de după cele înalte sunt aproape la fel); arată cât de agitată e luna următoare. Pe pagină nu se scrie nimic care să sune a semnal de cumpărare sau de vânzare. Se spune din ce zi sunt pozițiile și sondajul când contează (o cădere de joi nu e în sondajul de miercuri).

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
  - **[R15]** numele secțiunilor stau într-o capsulă mică: neagră pe pagina albă, de sticlă pe cardul negru. Fără liniuța portocalie din fața titlurilor. Începuturile de paragraf din cardul negru sunt portocalii; **[R24]** în „Bulls vs Bears”, cele două părți stau una sub alta, numite în cuvinte („Optimiștii” / „Pesimiștii”) și însoțite de o săgeată mică: în sus și albastră la optimiști, în jos și portocalie la pesimiști;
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

## 9. De la o săptămână la alta

Ordinea de lucru pentru o ediție nouă, cu ce s-a învățat la primele două (14 și 21 decembrie 2026). Formatul paginii e cel aprobat la R1–R24; o ediție nouă schimbă doar conținutul.

1. **Ediția publicată nu se mai atinge.** Editorul (19 dec. 2026): „raportul pentru săptămâna trecută rămâne acela”. Ediția nouă primește folderul ei, `editions/<data de luni>/`. Niciun script nu se mai rulează cu folderul unei ediții publicate: `sentiment_index.py`, `week_numbers.py --write` și `build.py` îi rescriu fișierele. Dacă s-a întâmplat, fișierele se readuc din git (`git checkout -- editions/<data>`).
2. **Datele, în această ordine:** `fetch_data.py editions/<data>` → `week_numbers.py editions/<data> --write` → `sentiment_data.py` → rândul săptămânii în `data/sentiment/aaii.csv` → `data/sentiment.json` al ediției (aceleași cifre AAII, cu săptămâna dinainte și cea de acum patru săptămâni) → `sentiment_index.py editions/<data>` → `build.py editions/<data> ro`, apoi `en`.
3. **Capcane la date.** Cifrele AAII se citesc de pe pagina de rezultate (`aaii.com/sentimentsurvey/sent_results`); fișierul `sentiment.xls` poate fi cu luni în urmă. CFTC răspunde doar cererilor cu antet de browser. Citirea indicelui folosește raportul CFTC public de cel puțin trei zile: `inputs.cftc_report_date` din `sentiment_index.json` spune care, și aceea e ziua care se scrie pe pagină. Lista ședințelor Fed (`FOMC_DECISIONS` în `week_numbers.py`) se completează când Fed publică un calendar nou; fără ea nu se calculează șansa dedusă din futures.
4. **Cercetarea:** întâi prețurile zilei cu zi și calendarul, apoi relatările din fiecare zi (cauza numită în ziua respectivă), apoi sursele primare pentru tot ce ajunge pe pagină: comunicatele băncilor centrale, BLS și BEA, calendarul bursei, iar pentru companii anexa 99.1 a formularului 8-K de pe sec.gov (site-urile companiilor refuză adesea cererile automate). O cifră care nu a putut fi citită la sursă nu intră pe pagină dacă există alta, citită, care spune același lucru.
5. **Ce se întâmplă cu ediția trecută:** condiția ei („Ne înșelăm dacă…”) se compară cu ce a urmat și se notează în `feedback.md` și în `sources.md` al ediției noi; consensul scris atunci se compară cu rezultatul. Textul publicat nu se rescrie.
6. **Scrisul pe pagină.** Titlul mare nu repetă cifra din titlul „Market Pulse”. Un termen care cere explicație („fără alimente și energie”) se explică o singură dată. O măsură se numește exact: „inflația PCE de bază: 3,3%” nu e „inflația PCE: 3,3%”. Când relatările dau mai multe cauze pentru o zi, pagina o numește pe cea a agenției și nu leagă de ea mișcările din zilele dinainte.
7. **Analiza de sub indicele de sentiment** pornește de la ce e neobișnuit în citirea de acum (unde se despart grupele). Dacă `analysis` nu are statistica pentru asta, se adaugă în `sentiment_index.py` (fără a schimba metoda indicelui), cu praguri rotunde, fixate înainte de a vedea ce a urmat, și cu regula scrisă în json. Lângă „distanța s-a micșorat” se spune și ce a făcut S&P 500 și cât de des face asta oricum („cât de obicei”), ca propoziția să nu sune a semnal.
8. **Potrivirea pe pagină.** Prima variantă iese de regulă prea lungă: se taie, nu se micșorează litera. Un card de sticlă cu mai mult de patru rânduri înalță coperta și ia circa 4,6 mm din ambele coloane: cardurile se țin la cel mult patru rânduri. Nota de subsol rămâne pe un rând. Ultimul rând al unui paragraf nu rămâne dintr-un singur cuvânt. După fiecare tăiere se reconstruiesc ambele limbi; engleza iese mai scurtă decât româna.
9. **Livrarea:** se verifică PNG-ul și PDF-ul ambelor limbi, se scriu `sources.md` (ora-limită, tabelul faptelor cu starea verificării, ce nu a intrat, previzualizările citite, temele comparate, textul publicat cuvânt cu cuvânt), `feedback.md` și `CHANGELOG.md`, apoi commit și push pe ramura de lucru. La livrare se spune ce e neconfirmat.
