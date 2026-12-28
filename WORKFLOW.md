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
  - cel mult 540 de cuvinte de citit (fără nota de subsol); construirea se oprește peste această limită (**[R28]**: 475 până la 21 dec. 2026, când editorul a cerut text în locul rămas liber în cardul temei; **[R21]**: explicația de sub grafic a luat locul unui grafic; 450 la R16, 400 la R7, 850 la început);
  - **[R16]** fiecare bloc aduce cel puțin un fapt nou, cu cifră și sursă, pe care cititorul nu îl avea din titlu. Un fapt apare o singură dată pe pagină: în cardul de sticlă, în grafic sau în text. Cuvintele câștigate din repetări se dau faptelor noi, nu explicațiilor;
  - afirmații clare, la indicativ: cine, ce a făcut, cu cât. Fără expresii, fără metafore, fără propoziții care doar pregătesc ideea;
  - fără explicații despre cum au fost calculate cifrele („închiderea de vineri față de…”): acelea stau în `sources.md`;
  - un termen tehnic apare doar dacă e necesar și se explică pe loc, în câteva cuvinte („randamentul”, „marja brută”, „prețurile futures”);
  - fără abrevieri de specialitate (RPO, capex, pb în text, m/m);
  - fiecare bloc are o singură idee; ce nu ajută cititorul să răspundă la una dintre cele trei întrebări ale ediției se scoate.
- **[R26]** „Market Pulse” răspunde direct la „de ce a scăzut” și „de ce a crescut”: fiecare paragraf începe cu cauza, într-o propoziție scurtă („A scăzut din cauza dobânzilor.” / „A crescut datorită acțiunilor AI.”), apoi vine dovada, cu cifra ei. Când cauza e judecata noastră, se spune („Credem că a contat Oracle: …”). Dacă o săptămână are și scădere, și creștere, fiecare primește paragraful ei. Titlul mare poate spune același lucru în două propoziții („Dobânzile au tras bursa în jos. Acțiunile AI au ridicat-o.”).
- **[R28]** Nicio coloană nu rămâne cu loc gol vizibil: după ce pagina încape, se citește din raportul construirii locul liber al fiecărei coloane (`spareMm`). Peste circa 15 mm liberi într-o coloană, acolo se adaugă conținut, nu spațiu: un exemplu recent cu cifra lui, mecanismul din spatele unui argument (R27), al doilea motiv al poziției noastre. Nu se adaugă fapte fără legătură cu tema și nu se repetă un fapt de pe pagină (R16). Cardul temei e primul loc în care se adaugă.
- **[R27]** Când cauza unei mișcări trece printr-un mecanism economic pe care nu orice cititor îl știe (de ce majorează banca centrală dobânda când crește inflația; de ce scad acțiunile când cresc randamentele), mecanismul se explică într-o propoziție, la prima apariție, în cuvinte obișnuite („Fed combate inflația scumpind creditul, ca să reducă cheltuielile, așa că investitorii se așteaptă la o nouă majorare a dobânzii”). O singură dată pe pagină; nu e un fapt al săptămânii și nu ia locul dovezii.
- **[R25]** Româna se scrie prima, direct în română, cum ar scrie-o un analist român; engleza se scrie după ea. Niciuna nu e traducerea celeilalte propoziție cu propoziție. Numele secțiunilor rămân în engleză. Înainte de construire, fiecare propoziție românească se citește cu voce tare și se rescrie tot ce un cititor român n-ar spune. Din ediția din 21 dec. 2026 (cum a ieșit prima dată → cum se spune): „Au raportat peste așteptări” → „Rezultate peste așteptări”; „Acțiunile au revenit” → „Bursa și-a revenit”; „cumpărătorii s-au întors la producătorii de cipuri” → „investitorii au cumpărat din nou acțiuni ale producătorilor de cipuri”; „Piața dă 84% șanse unei majorări” → „Piața estimează la 84% probabilitatea ca Fed să majoreze”; „se așteaptă 3,3%” → „estimată la 3,3%”; „bursa SUA închide devreme” → „bursa se închide mai devreme”; „indicele în care fiecare companie cântărește la fel” → „indicele în care toate companiile au aceeași pondere”; „Revenirea n-a fost a tuturor” → „creșterea a venit de la câteva companii mari, nu de la toată bursa”; „Testul e cifra de miercuri” → „Miercuri aflăm dacă…”; „veștile bune nu mai ajung”, „dinaintea saltului”: scoase. Lista se completează la fiecare corectură. Stilul telegrafic care apare la scurtare (propoziții fără verb, două puncte în loc de legătură, cuvinte de legătură tăiate) se repară scoțând un fapt, nu legăturile.
- **[R25]** O interpretare se scrie ca propoziție întreagă, cu trei părți: ce credem („Nu credem că temerile au trecut”), pe ce ne sprijinim (faptul, cu cifra lui) și ce urmează din asta (ce ne așteptăm să se întâmple, ce ne-ar contrazice). Nu se comprimă într-o formulă („Revenirea a corectat o vânzare exagerată”, „Teama a ieșit din opțiuni, nu și din prețuri”) și nu se lasă cititorului legătura dintre două fapte puse alături. Lanțul se spune pas cu pas („O cifră mai mare ar face mai probabilă o nouă majorare a Fed, iar randamentul pe 10 ani ar putea trece din nou de 5%. Atunci ne așteptăm ca acțiunile AI să scadă”). Când nu e loc pentru interpretarea întreagă, iese un fapt, nu o parte din ea.

## 6. Verificarea

- Fiecare cifră importantă se verifică din nou la sursa originală; variațiile se recalculează din datele salvate.
- Se verifică datele și orele (fusul orar scris lângă oră). **[R5]** O oră care nu a putut fi confirmată din sursa oficială nu se publică; rămâne doar ziua.
- Textul se compară cu graficul și cu rândul de cifre de sus.
- Ce nu a putut fi verificat se trece în `sources.md`, nu în ediție.
- **[R29]** O cauză luată dintr-o relatare se compară cu prețul care ar fi trebuit să se miște dacă ea e adevărată (pentru „dobânzile”: randamentele din aceeași zi, din `treasury.csv`). Dacă prețul nu s-a mișcat așa, pagina spune ce arată prețurile. Detalii la pasul 10, „Cauza se verifică pe prețuri”.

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

### Tema săptămânii: altă teză decât săptămâna trecută, o ipoteză verificată [R26]

Cerința editorului (21 dec. 2026): „Ce informație spui diferit de ultimul raport? Aș vrea să răspundem mai clar la de ce a scăzut/crescut S&P 500 și să abordăm și teme mai interesante sau ipoteze controversate”.

- Înainte de alegerea temei se pun alături teza ediției trecute și teza propusă. Dacă sunt aceeași idee cu cifre noi (14 dec.: „mai sunt bani pentru centrele de date AI?”; 21 dec., primele două variante: „rezistă revenirea dacă dobânzile mai cresc?”, cu aceiași bani pentru AI ca explicație), tema se schimbă. Faptele noi nu fac o temă nouă.
- Tema e o întrebare la care cititorul vrea răspunsul acum („A fost marți minimul?”) și pornește de la o idee răspândită sau contestată („cele mai mari creșteri apar în piețele care scad”), pe care o verificăm cu date proprii: o numărătoare pe istoric, făcută de un script din repo (`scripts/rally_study.py` e modelul), nu o cifră preluată. Numărătorile de până acum: `rally_study.py` (ce a urmat după creșteri mari în trei ședințe, 21 dec.) și `santa_study.py` (fereastra de sfârșit de an, 28 dec.). Titlul fiecărui argument („Pesimiștii: …”) se verifică pe aceeași numărătoare ca textul lui: la 28 dec., „după ferestrele ratate au venit cei mai răi ani” era fals și a fost schimbat înainte de livrare.
- În „Ce înseamnă · Pentru piețe” luăm poziție („Credem că…”), cu faptul pe care ne sprijinim și cu un prag verificabil care ne-ar contrazice (un nivel și un termen: „sub 6.893 în următoarele trei luni”). Poziția nu e o recomandare: nu spune nimănui ce să cumpere sau să vândă.
- În `sources.md` se scriu limitele numărătorii (câte cazuri, cum a fost ales pragul, ce ar arăta altfel) și ce subgrupe au fost încercate și lăsate pe dinafară.
- Două-trei teme controversate nefolosite se trec la sfârșitul `sources.md`, ca propuneri pentru editor.

## 9. De la o săptămână la alta

Ordinea de lucru pentru o ediție nouă, cu ce s-a învățat la primele două (14 și 21 decembrie 2026). Formatul paginii e cel aprobat la R1–R24; o ediție nouă schimbă doar conținutul.

1. **Ediția publicată nu se mai atinge.** Editorul (19 dec. 2026): „raportul pentru săptămâna trecută rămâne acela”. Ediția nouă primește folderul ei, `editions/<data de luni>/`. Niciun script nu se mai rulează cu folderul unei ediții publicate: `sentiment_index.py`, `week_numbers.py --write` și `build.py` îi rescriu fișierele. Dacă s-a întâmplat, fișierele se readuc din git (`git checkout -- editions/<data>`).
2. **Datele, în această ordine:** `fetch_data.py editions/<data>` → `week_numbers.py editions/<data> --write` → `sentiment_data.py` → rândul săptămânii în `data/sentiment/aaii.csv` → `data/sentiment.json` al ediției (aceleași cifre AAII, cu săptămâna dinainte și cea de acum patru săptămâni) → `sentiment_index.py editions/<data>` → `build.py editions/<data> ro`, apoi `en`. Opțional, după `sentiment_index.py`: `sentiment_history.py editions/<data>` reface pagina cu istoricul indicelui (`sentiment/econobeats-sentiment-index-istoric.html`); citește din folderul ediției, nu scrie în el. Pagina e pentru editor: istoricul e calculat acum, cu metoda de azi, iar pe pagina newsletterului valorile anterioare tot nu se scriu (regula indicelui rămâne).
3. **Capcane la date.** Cifrele AAII se citesc de pe pagina de rezultate (`aaii.com/sentimentsurvey/sent_results`); fișierul `sentiment.xls` poate fi cu luni în urmă. CFTC răspunde doar cererilor cu antet de browser. Citirea indicelui folosește raportul CFTC public de cel puțin trei zile: `inputs.cftc_report_date` din `sentiment_index.json` spune care, și aceea e ziua care se scrie pe pagină. Lista ședințelor Fed (`FOMC_DECISIONS` în `week_numbers.py`) se completează când Fed publică un calendar nou; fără ea nu se calculează șansa dedusă din futures. **Săptămâna cu sărbătoare:** când vinerea nu are ședință (25 dec. 2026), `week_numbers.py` ia ultima închidere a S&P 500 dinaintea ei; se verifică de mână că `week_end_close` e ziua corectă, că subsolul spune data ei („Prețuri la 24 decembrie 2026”), că în text zilele sunt numite cu numele lor, nu „vineri”, și că prețurile fondurilor din zilele de dividend nu ajung pe pagină (R35).
4. **Cercetarea:** întâi prețurile zilei cu zi și calendarul, apoi relatările din fiecare zi (cauza numită în ziua respectivă), apoi sursele primare pentru tot ce ajunge pe pagină: comunicatele băncilor centrale, BLS și BEA, calendarul bursei, iar pentru companii anexa 99.1 a formularului 8-K de pe sec.gov (site-urile companiilor refuză adesea cererile automate). O cifră care nu a putut fi citită la sursă nu intră pe pagină dacă există alta, citită, care spune același lucru.
5. **Ce se întâmplă cu ediția trecută:** condiția ei („Ne înșelăm dacă…”) se compară cu ce a urmat și se notează în `feedback.md` și în `sources.md` al ediției noi; consensul scris atunci se compară cu rezultatul. Textul publicat nu se rescrie.
6. **Scrisul pe pagină.** Româna întâi, interpretările ca propoziții întregi (R25, pasul 5). Titlul mare nu repetă cifra din titlul „Market Pulse”. Un termen care cere explicație („fără alimente și energie”) se explică o singură dată. O măsură se numește exact: „inflația PCE de bază: 3,3%” nu e „inflația PCE: 3,3%”. Când relatările dau mai multe cauze pentru o zi, pagina o numește pe cea a agenției și nu leagă de ea mișcările din zilele dinainte.
7. **Analiza de sub indicele de sentiment** pornește de la ce e neobișnuit în citirea de acum (unde se despart grupele). Dacă `analysis` nu are statistica pentru asta, se adaugă în `sentiment_index.py` (fără a schimba metoda indicelui), cu praguri rotunde, fixate înainte de a vedea ce a urmat, și cu regula scrisă în json. Lângă „distanța s-a micșorat” se spune și ce a făcut S&P 500 și cât de des face asta oricum („cât de obicei”), ca propoziția să nu sune a semnal.
8. **Potrivirea pe pagină.** Prima variantă iese de regulă prea lungă: se taie, nu se micșorează litera. Un card de sticlă cu mai mult de patru rânduri înalță coperta și ia circa 4,6 mm din ambele coloane: cardurile se țin la cel mult patru rânduri. Nota de subsol rămâne pe un rând. Ultimul rând al unui paragraf nu rămâne dintr-un singur cuvânt. După fiecare tăiere se reconstruiesc ambele limbi; engleza iese mai scurtă decât româna.
9. **Livrarea:** se verifică PNG-ul și PDF-ul ambelor limbi, se scriu `sources.md` (ora-limită, tabelul faptelor cu starea verificării, ce nu a intrat, previzualizările citite, temele comparate, textul publicat cuvânt cu cuvânt), `feedback.md` și `CHANGELOG.md`, apoi commit și push pe ramura de lucru. La livrare se spune ce e neconfirmat. **Punerea în platformă** se face doar la cererea editorului („pune market outlook în platformă”), după livrare: din repo-ul platformei (`ECONOBEATS/econobeats`, ramura `main`: întâi `git fetch origin main`), `node scripts/outlook-upload.mjs <ediția-en.pdf> <ediția-ro.pdf> --dry-run`, apoi aceeași comandă fără `--dry-run`. Rezultatul: postarea publică `market-outlook-<data>` din Insights, categoria Market Weekly, cu pagina în limba cititorului. Se verifică `www.econobeats.com/insights?post=market-outlook-<data>` în ambele limbi. O ediție deja încărcată se reîncarcă doar dacă editorul cere o corectură.

## 10. Market Update: raportul de urgență de la mijlocul săptămânii [R29]

Al doilea produs, pe lângă ediția de luni. Editorul, 22 dec. 2026: „Definește încă un raport de update (emergency update) care are rol de a fi trimis la mijlocul săptămânii, dar doar atunci când avem un eveniment semnificativ care s-a petrecut și despre care un investitor trebuie să aibă răspuns atunci și interpretare.”

De la editor vin: că raportul există, că se trimite la mijlocul săptămânii, doar la un eveniment semnificativ, și că dă un răspuns și o interpretare. **Pragurile porții A sunt confirmate de editor** (22 dec. 2026: „Păstrează pragurile”, la întrebarea dacă rămân cele care dau cam trei rapoarte pe an într-un an obișnuit). **Structura paginii e și ea aprobată** (22 dec. 2026: „Păstrează formatul”, R36). Restul acestui pas (numele „Market Update”, lista evenimentelor fără mișcare de preț, limitele, limita de cuvinte) e propunerea noastră și rămâne **neconfirmat** până o vede editorul; ce corectează el devine regulă, cu numărul ei.

### Când se scrie: două porți, amândouă obligatorii

**Poarta A, măsurabilă** (`python3 scripts/update_check.py updates/<data trimiterii>`). S-a întâmplat ceva mare la ultima închidere a burselor americane dacă e adevărat cel puțin unul:

| Declanșator | Prag | De câte ori din 2003 |
|---|---|---|
| S&P 500, într-o zi | ±3% sau mai mult | 150 de zile (6,2 pe an, adunate în crize) |
| S&P 500, în trei ședințe | −5% sau mai mult, prima oară în 5 ședințe | 30 |
| S&P 500, minim | cea mai joasă închidere din ultimele 126 de ședințe (șase luni), prima oară în 10 ședințe | 26 |
| S&P 500, față de record | închide la 10% sau la 20% sub recordul închiderilor, prima oară în 63 de ședințe | 11, respectiv 4 |
| VIX | închide la 30 sau peste, prima oară în 21 de ședințe; ori urcă 35% într-o zi | 24, respectiv 29 |
| Randamentul SUA la 10 ani | ±0,20 puncte procentuale într-o zi | 33 |

Fără mișcare de preț, poarta A se deschide și la unul dintre aceste evenimente, verificate de mână: o bancă centrală mare (Fed, BCE) decide între ședințe; tranzacționarea e oprită pe o bursă mare; o bancă de importanță sistemică sau un stat din G7 nu își plătește o datorie.

Pragurile sunt puse pe istoric, nu din ochi: `python3 scripts/update_check.py --history` arată că, din 2003 până în decembrie 2026, au fost 137 de săptămâni cu un declanșator la o închidere de luni până joi, adică 3 într-un an obișnuit (mediana), niciuna în 2005, 2012 și 2014 și 26 în 2008. În 2026: patru (5 nov., 19 nov., 23 nov., 15–17 dec.). Un prag se schimbă doar cu această numărătoare refăcută și cu o intrare în `CHANGELOG.md`.

**Poarta B, a editorului.** Poarta A spune că s-a mișcat ceva, nu că avem ce spune. Raportul se scrie doar dacă răspunsul e „da” la toate trei:

1. **Cauza poate fi numită și verificată?** Două surse, una primară unde există. Și cauza se potrivește cu ce au făcut prețurile în aceeași zi: dacă spunem „dobânzile”, randamentele trebuie să fi urcat; dacă spunem „panică”, VIX trebuie să fi sărit (vezi „Cauza se verifică pe prețuri”, mai jos).
2. **Investitorul are o întrebare care nu poate aștepta până luni?** Da, dacă evenimentul schimbă teza sau atinge condiția („Ne înșelăm dacă…”) ediției de luni, ori dacă nu era în calendarul ei. Nu, dacă e un eveniment programat care a ieșit cât se aștepta.
3. **Avem un răspuns, nu doar o relatare?** O poziție („Credem că…”), pe ce se sprijină și un prag verificabil cu termen scurt.

Un singur „nu” oprește raportul: evenimentul intră în ediția de luni. Fiecare deschidere a porții A se notează în `updates/LOG.md`, cu cele trei răspunsuri, fie că s-a trimis, fie că nu.

**Limite.** Cel mult un raport pe săptămână; al doilea doar dacă a fost atins pragul „Ne înșelăm dacă” al primului. Niciunul pentru închiderea de vineri: aceea e a ediției de luni. Se trimite înainte de deschiderea burselor americane din ziua următoare (16:30, ora României); dacă nu e gata până atunci, nu se mai trimite. Trimiterea o hotărăște editorul, ca la orice ediție.

### Ce conține pagina

**Formatul de mai jos e aprobat de editor** (22 dec. 2026, pe exemplul din `updates/2026-12-22/`, la întrebarea „Rămâne acesta formatul pentru Market Update?”: „Păstrează formatul”). Un Market Update nou pornește de la acest exemplu; nu se propune alt aspect fără ca el să-l ceară.

O pagină A4, pe aceeași identitate ca ediția de luni (aceleași fonturi și carduri; `template/update.html.j2`, stilurile în `template/edition.css`), cu o singură deosebire de culoare. **[R30]** Lumina din spatele suprafețelor negre (copertă, cardul negru, subsol) e **roșie**, nu albastră (`--light: 214, 24, 32` pe `.update`). Editorul, 22 dec. 2026: „fă-l cu roșu”, apoi, după ce schimbasem accentul: „mă refeream la culoarea de fundal”. Accentul rămâne portocaliu, ca în ediția de luni; negrul, albul, sigla și linia albastră a graficului nu se schimbă. Cel mult 480 de cuvinte, cu un sfert mai puțin decât ediția de luni. Fiecare cifră vine din `data/numbers.json`, ca `{nume}`.

Pagina e alcătuită din benzi pe toată lățimea, nu din cele două coloane ale ediției de luni **[R32]** (editorul, 22 dec. 2026, după R31: „schimbă formatul puțin mai mult”):

- **Coperta:** „Market Update” și data trimiterii; titlul mare e răspunsul, nu știrea; sub el o propoziție-două cu ce s-a întâmplat și de ce (`deck`); apoi **cifrele zilei pe o bandă de sticlă**: șase, pe un rând, schimbarea mare (cu semn) și nivelul mic sub ea, cu data lor dedesubt. Cele trei carduri de sticlă ale ediției de luni nu apar aici.
- **Banda 1, două jumătăți:** în stânga „What Happened”: titlul cu cifrele mișcării, pe cel mult două rânduri, și graficul S&P 500 pe trei luni, cu maximul și ultima închidere numite, zilele de la închiderea de vineri în portocaliu (sau, cu `chart.orange_from_low`, cele de la minimul anterior încoace, **R35**) și nivelul cu care se compară mișcarea (minimul anterior) ca linie punctată cu nume (`chart.mark_label`, R31); în dreapta „De ce a scăzut / a crescut” **[R31]**: explicația în patru pași numiți, legați de o linie pe stânga: *Cifra* (ce a apărut), *Ce urmează de obicei* (mecanismul într-o propoziție, R27), *Ce a urmat* (ce au făcut de fapt prețurile care trebuiau să se miște, regula de mai jos) și *Ce credem* (interpretarea noastră, cu bulina portocalie). Fiecare pas spune un singur lucru. Cele două jumătăți au aceeași înălțime (se potrivește `layout.chart_height`).
- **Banda 2, „Ce urmează”:** evenimentele cu dată din zilele următoare, pe un rând, fiecare cu o bulină portocalie (`next.events`: data mică, evenimentul îngroșat).
- **Banda 3, cardul negru, „The Question”, pe toată lățimea:** întrebarea investitorului și, pe același rând, răspunsul în portocaliu („Începe o scădere mai mare? *Credem că nu.*”); sub ele trei coloane: dovada în două propoziții și comparația desenată, ziua de atunci față de ziua de acum (două bare pentru fiecare măsură, gri atunci, portocaliu acum, fiecare cu data și cifra ei; `answer.compare.rows` alege măsurile, cel mult trei: `day_fall` scăderea din zi, `vix`, `below_record` distanța sub maxim, `y10` randamentul la 10 ani, **R35**; desenată de `compare_svg` din `update.prior_six_month_low` și `update.now`); „Față de ediția de luni”: ce e nou și cum stă condiția publicată luni, spusă cinstit; „Ce înseamnă”: pentru piețe, încheiat cu „Ne înșelăm dacă…” și un termen (până vineri, până la următoarea ediție), și pentru investitor, fără recomandări.
- **Sursele, [R33]:** stau doar jos, în nota din subsol, toate la un loc („Surse: …”); sub grafice nu se mai scrie „Sursa: …”. Sub graficul indicelui rămâne doar cheia culorii („Portocaliu: de la închiderea de vineri…”), iar comparația desenată nu are nimic dedesubt. Editorul, 22 dec. 2026: „sursele pune-le doar jos”; regula e numai a acestui raport („Doar pe Market Update”): ediția de luni păstrează sursa mică sub grafice. Fiecare sursă a unei cifre de pe pagină trebuie să fie în lista din subsol.
- **Verificarea paginii:** `render.mjs` măsoară aerul dintre cele trei benzi (între 6 și 40 mm cu totul); coloanele din interiorul unei benzi se potrivesc din text, la vedere, cu captura.
- **Ce nu are:** indicele de sentiment (sondajul și pozițiile lui sunt săptămânale; rămâne al ediției de luni), tema săptămânii, „Bulls vs Bears”.

Regulile de scris ale ediției de luni se aplică toate: româna întâi (R25), fără „săptămâna aceasta”, niciun cuvânt singur pe ultimul rând, fără recomandări de investiții, fiecare cifră cu data ei.

### Pașii (două-trei ore, nu o zi)

1. `python3 scripts/fetch_data.py updates/<data trimiterii>`, după închiderea burselor americane (după 23:20, ora României; o descărcare din timpul ședinței aduce un preț în mers, pe care `update_check.py` îl ignoră și o spune).
2. `python3 scripts/update_check.py updates/<data>`: poarta A și tabelul zilei.
3. Poarta B, cu răspunsurile scrise în `updates/LOG.md`. La un „nu”, folderul se șterge și rândul din jurnal rămâne.
4. Cercetare doar pe eveniment: comunicatul sau datele de la sursă, două relatări din ziua respectivă, ediția de luni recitită (teza, condiția, calendarul). Fără studii noi: o numărătoare intră pe pagină doar dacă un script din repo o dă deja.
5. `update_check.py updates/<data> --write`, apoi `content.ro.json`, apoi `content.en.json`.
6. `python3 scripts/build.py updates/<data>`: aceleași verificări ca la ediția de luni (o pagină, fontul, nimic tăiat, 6–40 mm liberi pe coloană, 480 de cuvinte). Se citesc PNG-urile ambelor limbi.
7. `sources.md` în folderul raportului (ora-limită, faptele cu starea verificării, ce e interpretare), apoi editorul.
8. După: ediția de luni spune ce s-a întâmplat cu condiția raportului; `feedback.md` primește rândul lui „De comparat”. Un raport trimis nu se mai modifică și niciun script nu se mai rulează pe folderul lui (pasul 9, punctul 1).

### Cauza se verifică pe prețuri

Lecția de la construirea primului model (pe evenimentul din 15 dec. 2026): pentru marți, 15 dec. 2026, relatările spuneau că bursa a scăzut de teama dobânzilor, după prețurile de producție. În aceeași zi însă randamentul la 10 ani a coborât (4,86% → 4,84%), cel la 2 ani la fel (4,72% → 4,67%), iar șansa dedusă din futures pentru majorarea din ianuarie a rămas 82%. O cauză preluată dintr-o relatare se compară, înainte de a ajunge pe pagină, cu prețul care ar fi trebuit să se miște dacă ea e adevărată; dacă nu s-a mișcat, pagina spune ce arată prețurile și numește relatarea ca relatare. Regula e valabilă și pentru ediția de luni (pasul 6).

### Modelul

`updates/2026-12-22/` e un exemplu, nu un raport trimis **[R35]**: arată formatul pe datele din ziua în care a fost făcut (închiderea de luni, 21 dec. 2026), la cererea editorului („Refă pe datele de azi”). În ziua aceea poarta A nu s-a deschis, deci un raport adevărat nu s-ar fi scris; pe pagină scrie în portocaliu, lângă dată, „Exemplu, netrimis”, iar nota din subsol spune că niciun prag nu s-a deschis. Se poate reconstrui și modifica până când editorul aprobă formatul.

Primul exemplu era scris pe evenimentul din 15 dec. 2026 (S&P 500 la cea mai joasă închidere din șase luni), cu datele tăiate la acea zi; e în istoricul git (commit `9b15031`, `updates/2026-12-16/`). Lecția lui **[R34]**: un exemplu pe un eveniment trecut nu trebuie să poată fi citit drept raportul de azi (editorul, 22 dec. 2026, cu graficul ediției de luni alături: „e ciudat că luni arată așa graficul și acum îl prezinți ca și cum n-ar fi urcat”). Un exemplu se face pe datele zilei și spune la vedere că e exemplu.

### Fondurile, în ziua dividendului

Lecția exemplului din 22 dec. **[R35]**: luni, 21 dec. 2026, fondurile sectoriale SPDR arătau 5 sectoare din 11 în scădere (XLP −2,11%), iar două relatări spuneau că a scăzut unul singur (−0,85%). Diferența e, cel mai probabil, dividendul trimestrial: în ziua în care îl plătește, prețul unui fond scade cu suma plătită, fără ca sectorul să scadă. La sfârșit de martie, iunie, septembrie și decembrie, schimbarea pe o zi a unui fond (sectoarele, RSP, SMH) nu se scrie pe pagină fără o a doua sursă; pentru indici (^GSPC, ^VIX) problema nu există.

## 11. Thematic Report: raportul tematic pe 4–5 pagini [R37]

Are folderul lui, `thematic/`, cu propriul șablon și propriile scripturi; regulile sunt în [`thematic/SPEC.md`](thematic/SPEC.md). Din pașii de mai sus rămân valabile: româna întâi, o idee contestată verificată prin numărătoarea noastră, „Credem că…” cu „Ne înșelăm dacă…”, „Bulls vs Bears”, sursele mici sub grafice, cifrele calculate la construire. În plus: fotografii reale cu licență notată în `images.json`, o singură serie de preț numită în text, iar faptele luate din relatări sunt trecute separat în `sources.md`.
