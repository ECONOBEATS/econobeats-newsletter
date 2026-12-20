# Industry Research: ce a spus Robert

Cuvintele lui, în ordinea în care au venit, și ce s-a schimbat după fiecare. Regulile care rezultă sunt în `SPEC.md`. Observațiile lui despre Market Outlook (`../feedback.md`) rămân valabile și aici: puțin text, afirmații clare, un singur font, albastru cu portocaliu, surse foarte mici.

## 20 dec. 2026 — cele două mesaje de pornire

„UPDATE — EconoBeats Industry Research” și „UPDATE — Industry Classification & Sector Context”: structura pe șapte pagini, limita de lungime, vizual înainte de text, regulile pentru fotografii, harta sectorului pe pagina 1, ordinea industriilor. Rezumate în `SPEC.md`.

Citirea mea: tabelul cu priorități e ordinea edițiilor, deci prima ediție e Residential Construction, Statele Unite, întâi în engleză. De confirmat cu Robert.

## 20 dec. 2026 — după prima variantă

> „Industry cycle poate fi reprezentat mai bine altfel decât matrix. Separă mai bine secțiunile (găsește un mod, poate nu bare). Industry map trebuie încadrat separat, făcut cumva să îți explice și celelalte ramuri, să știm clar ce nu intră în research și despre ce vorbim exact.”

Ce s-a schimbat:

- **Ciclul**: matricea cu patru cadrane a fost scoasă de pe pagina 5. În locul ei: o curbă a ciclului, cu cele patru faze în ordinea lor, pe care stau industria și economia, și, alături, seria industriei față de media ei pe zece ani, cu golul dintre ele colorat. Matricea a rămas în cod (`quadrant` în `engine/charts.py`), nefolosită.
- **Secțiunile**: fiecare secțiune stă în fișa ei, cu chenar fin și colțuri rotunjite (`.bx` în `template/report.css`), fără linii între blocuri. Cardurile negre și fotografiile sunt celelalte două feluri de bloc.
- **Harta sectorului**: fișă separată pe pagina 1, cu legendă (drumul / acest raport / neacoperit), ramurile vecine în gri cu două-trei cuvinte despre fiecare și trei casete dedesubt: ce e în raport, ce apare doar ca context, ce nu e acoperit.

Nearătat încă lui Robert în această formă; părerea lui se adaugă aici.
