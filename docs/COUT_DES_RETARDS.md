# Cost of delays in dollars / Coût des retards en dollars

**[English](#english) · [Français](#français)**

<a id="english"></a>
## English

The monthly briefing and the yearly review give an order of magnitude of the cost of arrival delays, calculated by the code (not by the AI).

**Calculation.** Arrival delay minutes of Delta flights (BTS column `arr_delay`) × **$98.41 per minute**. This is the average cost of one minute of aircraft block time (taxi and flight) for US airlines in 2025, published by Airlines for America: crew $37.01, fuel $29.34, maintenance $18.35, aircraft $9.76, other $3.95. Source: https://airlines.org/dataset/u-s-passenger-carrier-delay-costs/

**What the briefing shows.**
- Monthly briefing: `Estimated cost of arrival delays in July: about $4.9 M per year on average, up to $6.0 M in 2024` (MCO).
- Yearly review: a "Delay cost / year" column for each month, then the yearly total and the share of the months to prepare (MCO: about $33 M per year, 65% of it in the months to prepare).

**Limits, to say in the oral presentation.** It is an order of magnitude, not accounting:
- one minute of waiting at the gate costs less than one minute in flight (less fuel);
- costs for passengers and missed connections are not counted;
- cancelled flights have no delay minutes, so they are not counted either.

**Data.** `src/construire_fichier_bts.py` adds the `arr_delay` column (sum of the minutes per cause of the delayed flights, same definition as the BTS: checked, the sum of the five causes equals `arr_delay` over the whole official file). `src/alleger.py` keeps it in `donnees/Airline_Delay_Cause.csv`. Until the monthly update has run, the file does not have the column: the briefing then stays exactly as before, with no cost line.

**Why not in the AI note.** The prompt forbids the AI to talk about costs. The number stays in the part calculated by the code, and the number check does not see it as an invention.

**To do after the merge.**
1. GitHub → **Actions** → "Data update" → **Run workflow** (about 45 minutes). Or wait for the 20th of the month.
2. In Dify, paste `dify/noeud_code_calcul.py` again into **each** "calcul" node: A (On-demand briefing), C (Monthly briefing) and the second calculation of C (October yearly review). Then Publish, and for A: **Workflow as Tool → Update**.

---

<a id="français"></a>
## Français

La fiche du mois et le bilan annuel donnent un ordre de grandeur du coût des retards à l'arrivée, calculé par le code (pas par l'IA).

**Calcul.** Minutes de retard à l'arrivée des vols Delta (colonne `arr_delay` du BTS) × **98,41 $ par minute**. C'est le coût moyen d'une minute de vol (roulage et vol) des compagnies américaines en 2025, publié par Airlines for America : équipage 37,01 $, carburant 29,34 $, maintenance 18,35 $, avion 9,76 $, autres 3,95 $. Source : https://airlines.org/dataset/u-s-passenger-carrier-delay-costs/

**Ce que la fiche affiche.**
- Fiche du mois : `Estimated cost of arrival delays in July: about $4.9 M per year on average, up to $6.0 M in 2024` (MCO).
- Bilan annuel : une colonne « Delay cost / year » par mois, puis le total annuel et la part des mois à préparer (MCO : environ 33 M$ par an, dont 65 % sur les mois à préparer).

**Limites, à dire à l'oral.** C'est un ordre de grandeur, pas une comptabilité :
- une minute d'attente à la porte coûte moins cher qu'une minute de vol (moins de carburant) ;
- les coûts pour les passagers et les correspondances manquées ne sont pas comptés ;
- les vols annulés n'ont pas de minutes de retard, donc ils ne sont pas comptés non plus.

**Données.** `src/construire_fichier_bts.py` ajoute la colonne `arr_delay` (somme des minutes par cause des vols en retard, même définition que le BTS : vérifié, la somme des cinq causes égale `arr_delay` sur tout le fichier officiel). `src/alleger.py` la garde dans `donnees/Airline_Delay_Cause.csv`. Tant que la mise à jour mensuelle n'a pas tourné, le fichier n'a pas la colonne : la fiche reste alors exactement la même qu'avant, sans ligne de coût.

**Pourquoi pas dans la note de l'IA.** Le prompt interdit à l'IA de parler de coûts. Le chiffre reste dans la partie calculée par le code, et le contrôle des chiffres ne le voit pas comme une invention.

**À faire après la fusion.**
1. GitHub → **Actions** → « Data update » (mise à jour des données) → **Run workflow** (environ 45 minutes). Ou attendre le 20 du mois.
2. Dans Dify, recoller `dify/noeud_code_calcul.py` dans **chaque** nœud « calcul » : A (Fiche à la demande), C (Fiche du 1er) et le deuxième calcul de C (bilan d'octobre). Puis Publish, et pour A : **Workflow as Tool → Update**.
