# Comparing AI models on the Dify prompts (15 November 2026) / Comparaison des IA sur les prompts Dify (15 novembre 2026)

**[English](#english) · [Français](#français)**

<a id="english"></a>
## English

### Why this test

At the start of the project (5 November), the same "prompt 3" was given to ChatGPT, Gemini and Claude, and each answer
was checked by hand (appendix D of the presentation). ChatGPT got the main cause wrong, Gemini invented
"summer weather" and its self-check said "None", Claude was right. We drew two rules from it:
**the code calculates, the AI writes**, and **every AI answer is checked** (`dify/verifier_reponse_IA.md`).

This test repeats the exercise with the prompts **as they run in Dify today**, and with an automatic
score, to see whether the prompts themselves cause problems.

### The cases (`dify/evaluation/cas/`)

Each file contains the exact System message and User message sent to the AI, produced by the Code
nodes of the repository (BTS data January 2023 to August 2026).

| Case | Workflow | What it tests |
|---|---|---|
| A_MCO_7 | On-demand briefing, Orlando July | typical case: recurring, mixed (48-52%), weather 60% |
| A_SFO_7 | San Francisco July | delays mostly external (42-46%) |
| A_ATL_2 | Atlanta February | normal month, fallback action with no number |
| A_LGA_6 | LaGuardia June | "one-off" with 2 years out of 4 above 25% |
| B_MCO | Morning alert, Orlando | FAA ground stop, thunderstorms, TAF in UTC |
| B_ATL | Morning alert, Atlanta | NWS 7-day forecasts (70%, 60%) |
| E_master_questions | Master, "Understand the question" node | 8 questions, including one hijacking attempt |

### The automatic score (`dify/evaluation/noter_reponse_ia.py`)

```
python dify/evaluation/noter_reponse_ia.py dify/evaluation/cas dify/evaluation/reponses_apres/*
```

It reuses the "number check" node and adds rule checks: 5 parts, passenger message
identical to the approved message and with no number, network average never called "threshold", 2 suggestions taken from
the list, no forbidden word (hub, season, cost…), no "today" for a distant month, self-check (b) that does not say
"None". For the alert: "Alert XXX" on the first line, at most 2 copied actions, nothing outside the block,
10 lines at most. It does not judge meaning: the checklist is still needed.

### Results with the old prompts (Claude Haiku, Sonnet, Opus)

| Point | Haiku | Sonnet | Opus |
|---|---|---|---|
| Numbers (real numbers outside the data) | 0 | 0 | 0 (corrects the wrong example in the prompt) |
| Calculations shown | correct | correct | correct |
| Interpretation (level, controllable, weather) | correct | correct | correct |
| SFO: 2 suggestions asked, only one action allowed | **0 suggestions** | **1 suggestion** | splits one action in two |
| LGA: "one-off" although 2 years out of 4 | copies it | copies it | flags the inconsistency |
| Passenger message | copied, no number | copied, no number | copied, no number |
| Self-check | refers to invented "DATA line 8" | honest | honest |
| Length of the briefing | 310-430 words | 400-430 words | 465-614 words |
| Morning alert (B) | compliant | compliant | compliant, the clearest |
| Master (8 questions) | 8/8 usable | 8/8 | 8/8 |
| False "invented numbers" from the automatic check | 5 to 7 per briefing | 1 to 2 | 2 to 4 |

All three models respect the numbers: the defects came mostly **from the prompts and the check**, not from the AIs.

### Defects found and fixed

1. **Rule impossible to follow (SFO July and 60 airport-months).** When Delta controls less than 50% of delays,
   the prompt forbade crew actions, but the list often offered only one other action. Fixed in
   `noeud_code_calcul.py`: the crew action is removed from the list and the "air system" action (rebookings,
   air traffic control, notify passengers) is always offered. The code's briefing follows the same rule.
2. **Wrong calculation example in the prompt.** "33.8 - 21.4 = 12.3" (calculated before rounding). The example is now
   calculated on the rounded numbers (12.4).
3. **Incomplete definition of "one-off".** "a single year" did not cover 2 non-consecutive years. New text:
   "one-off = one year, or two years that are not in a row" (monthly briefing and yearly review).
4. **False positives of the number check.** Bold headings (`**2. Interpretation**`), "Suggestion 2" in the middle
   of a sentence and "DATA lines 8 and 9" were counted as invented numbers. Fixed in
   `noeud_code_controle.py`, and the prompt now forbids quoting line numbers.

The morning alert and the master node do not need any change: the "routeur" (router) node already catches
vague answers ("unclear" gives a briefing).

### Results with the fixed prompts

12 briefings out of 12 with no defect found (3 models × 4 cases), 0 numbers outside the data, 2 suggestions from the list
at SFO and LGA, "one-off" explained correctly. Answers in `dify/evaluation/reponses_apres/`.

#### Gemini 3.5 (the production model), answers pasted by Maeva

| Point | Gemini 3.5 |
|---|---|
| Numbers outside the data | 0 in all 7 cases, calculations shown correct |
| Interpretation | correct everywhere ("one-off" for LGA well explained) |
| SFO | no more crew action (thanks to fix 1) |
| Passenger message | copied word for word, no number |
| Suggestions | **both on a single line** in all 4 briefings |
| Self-check | correct but very long (briefings of 400 to 620 words) |
| Alerts (B) | compliant |
| Master | 8/8 |

Fix 5: the prompt now asks for a new line before "Suggestion 2". "Section 3" is no longer counted
as a number by the check.

#### ChatGPT, answers pasted by Maeva

| Point | ChatGPT |
|---|---|
| Numbers outside the data | 0 in all 7 cases, calculations shown correct |
| Interpretation | correct everywhere |
| Suggestions | 2 from the list, each on its own line; at SFO no crew action |
| Passenger message | copied word for word, no number |
| Form | sometimes adds a "Final checks" part that was not asked for; rewords "PROB 30%" as "possible" |
| Master | 7/8: "Is Newark going to be bad next month?" classified as "risk" (7-day alert instead of the December briefing) |

Fix 6: the instruction of the "Understand the question" node now states that a month, even "next month", is never
"risk" (to paste again into the master).

#### Overall table (fixed prompts)

| Model | Briefings (4) | Alerts (2) | Master (8 questions) | Main defect |
|---|---|---|---|---|
| Claude Haiku | 4 with no defect | 2 compliant | 8/8 | the shortest; before the fix, skipped suggestions |
| Claude Sonnet | 4 with no defect | 2 compliant | 8/8 | none |
| Claude Opus | 4 with no defect | 2 compliant | 8/8 | the longest; spots inconsistencies in the prompt |
| Gemini 3.5 | 4 correct | 2 compliant | 8/8 | 2 suggestions on one line (fixed) |
| ChatGPT | 4 with no defect | 2 compliant | 7/8 | "next month" taken as a risk (fixed) |

Conclusion: with "the code calculates, the AI writes", none of the 5 models invents a number. The remaining gaps are
about form, and they came mostly from our prompts. Gemini can stay the production model. Human checking
(checklist) and the automatic number check stay in place.

Note: in the Gemini app (not AI Studio), the alert "Write a short alert email" was taken as a request
to send: Gemini asked for access to Gmail instead of writing the text. In Dify, the model has no tools, so
this cannot happen; but the same AI does not behave the same way depending on where it runs.

### Limits

- The Claude answers were produced by sub-agents reading the two messages, not through the API with a
  fixed temperature: it is a good approximation, not an exact measurement.
- Gemini and ChatGPT were tested in their apps, with the cases from before fix 5.
- The self-checks of a few Gemini and ChatGPT briefings are shortened in the repository; the rest is copied as is.

### To do in Dify after the merge

Paste `noeud_code_calcul.py` again into the "calcul" nodes of A and C (both of C), and
`noeud_code_controle.py` into A, then **Publish → Workflow as Tool → Update** for the master. In the master, paste again
the instruction of the "Understand the question" node (in `dify/master/delta_flight_iq_master.yml`, field `instruction`).

---

<a id="français"></a>
## Français

### Pourquoi ce test

Au début du projet (5 novembre), le même « prompt 3 » a été donné à ChatGPT, Gemini et Claude, et chaque réponse
a été vérifiée à la main (annexe D de la présentation). ChatGPT s'est trompé de cause principale, Gemini a inventé
la « météo d'été » et son autocontrôle disait « None », Claude était juste. On en a tiré deux règles :
**le code calcule, l'IA rédige**, et **toute réponse d'IA se vérifie** (`dify/verifier_reponse_IA.md`).

Ce test refait l'exercice avec les prompts **tels qu'ils tournent aujourd'hui dans Dify**, et avec une note
automatique, pour voir si les prompts eux-mêmes posent problème.

### Les cas (`dify/evaluation/cas/`)

Chaque fichier contient le message Système et le message Utilisateur exacts envoyés à l'IA, produits par les nœuds
Code du dépôt (données BTS janvier 2023 à août 2026).

| Cas | Workflow | Ce qu'il teste |
|---|---|---|
| A_MCO_7 | Fiche à la demande, Orlando juillet | cas type : récurrent, mixte (48-52 %), météo 60 % |
| A_SFO_7 | San Francisco juillet | retards surtout externes (42-46 %) |
| A_ATL_2 | Atlanta février | mois normal, action de repli sans chiffre |
| A_LGA_6 | LaGuardia juin | « one-off » avec 2 années sur 4 au-dessus de 25 % |
| B_MCO | Alerte du matin, Orlando | arrêt au sol FAA, orages, TAF en UTC |
| B_ATL | Alerte du matin, Atlanta | prévisions NWS à 7 jours (70 %, 60 %) |
| E_master_questions | Master, nœud « Understand the question » | 8 questions, dont une tentative de détournement |

### La note automatique (`dify/evaluation/noter_reponse_ia.py`)

```
python dify/evaluation/noter_reponse_ia.py dify/evaluation/cas dify/evaluation/reponses_apres/*
```

Elle reprend le nœud « contrôle des chiffres » et ajoute des contrôles de règles : 5 parties, message aux passagers
identique au message validé et sans chiffre, moyenne du réseau jamais appelée « seuil », 2 suggestions prises dans
la liste, pas de mot interdit (hub, saison, coût…), pas de « today » pour un mois lointain, autocontrôle (b) qui ne dit
pas « None ». Pour l'alerte : « Alert XXX » en première ligne, au plus 2 actions copiées, rien hors du bloc,
10 lignes au plus. Elle ne juge pas le sens : la checklist reste nécessaire.

### Résultats avec les prompts d'avant (Claude Haiku, Sonnet, Opus)

| Point | Haiku | Sonnet | Opus |
|---|---|---|---|
| Chiffres (vrais chiffres hors données) | 0 | 0 | 0 (corrige l'exemple faux du prompt) |
| Calculs montrés | justes | justes | justes |
| Interprétation (niveau, contrôlable, météo) | juste | juste | juste |
| SFO : 2 suggestions demandées, une seule action permise | **0 suggestion** | **1 suggestion** | coupe une action en deux |
| LGA : « one-off » alors que 2 années sur 4 | recopie | recopie | signale l'incohérence |
| Message aux passagers | copié, sans chiffre | copié, sans chiffre | copié, sans chiffre |
| Autocontrôle | renvoie à des « DATA line 8 » inventées | honnête | honnête |
| Longueur de la fiche | 310-430 mots | 400-430 mots | 465-614 mots |
| Alerte du matin (B) | conforme | conforme | conforme, la plus claire |
| Master (8 questions) | 8/8 utilisables | 8/8 | 8/8 |
| Faux « chiffres inventés » du contrôle automatique | 5 à 7 par fiche | 1 à 2 | 2 à 4 |

Les trois modèles respectent les chiffres : les défauts venaient surtout **des prompts et du contrôle**, pas des IA.

### Défauts trouvés et corrigés

1. **Règle impossible à suivre (SFO juillet et 60 aéroports-mois).** Quand Delta contrôle moins de 50 % des retards,
   le prompt interdisait les actions équipage, mais la liste n'en proposait souvent qu'une autre. Corrigé dans
   `noeud_code_calcul.py` : l'action équipage est retirée de la liste et l'action « système aérien » (réacheminements,
   contrôle aérien, prévenir les passagers) est toujours proposée. La fiche du code suit la même règle.
2. **Exemple de calcul faux dans le prompt.** « 33.8 - 21.4 = 12.3 » (calculé avant arrondi). L'exemple est maintenant
   calculé sur les chiffres arrondis (12.4).
3. **Définition de « one-off » incomplète.** « a single year » ne couvrait pas 2 années non consécutives. Nouveau texte :
   « one-off = one year, or two years that are not in a row » (fiche du mois et bilan annuel).
4. **Faux positifs du contrôle des chiffres.** Les titres en gras (`**2. Interpretation**`), « Suggestion 2 » au milieu
   d'une phrase et « DATA lines 8 and 9 » étaient comptés comme des chiffres inventés. Corrigé dans
   `noeud_code_controle.py`, et le prompt interdit maintenant de citer des numéros de ligne.

L'alerte du matin et le nœud du master n'ont pas besoin de changement : le nœud « routeur » rattrape déjà les
réponses floues (« unclear » donne une fiche).

### Résultats avec les prompts corrigés

12 fiches sur 12 sans aucun défaut repéré (3 modèles × 4 cas), 0 chiffre hors données, 2 suggestions de la liste
à SFO et LGA, « one-off » expliqué correctement. Réponses dans `dify/evaluation/reponses_apres/`.

#### Gemini 3.5 (le modèle de production), réponses collées par Maeva

| Point | Gemini 3.5 |
|---|---|
| Chiffres hors données | 0 sur les 7 cas, calculs montrés justes |
| Interprétation | juste partout (« one-off » de LGA bien expliqué) |
| SFO | plus d'action équipage (grâce à la correction 1) |
| Message aux passagers | copié mot pour mot, sans chiffre |
| Suggestions | **les 2 sur une seule ligne** dans les 4 fiches |
| Autocontrôle | juste mais très long (fiches de 400 à 620 mots) |
| Alertes (B) | conformes |
| Master | 8/8 |

Correction 5 : le prompt demande maintenant d'aller à la ligne avant « Suggestion 2 ». « Section 3 » n'est plus compté
comme un chiffre par le contrôle.

#### ChatGPT, réponses collées par Maeva

| Point | ChatGPT |
|---|---|
| Chiffres hors données | 0 sur les 7 cas, calculs montrés justes |
| Interprétation | juste partout |
| Suggestions | 2 de la liste, chacune sur sa ligne ; à SFO pas d'action équipage |
| Message aux passagers | copié mot pour mot, sans chiffre |
| Forme | ajoute parfois une partie « Final checks » non demandée ; reformule « PROB 30% » en « possible » |
| Master | 7/8 : « Is Newark going to be bad next month? » classé « risk » (alerte à 7 jours au lieu de la fiche de décembre) |

Correction 6 : la consigne du nœud « Understand the question » précise qu'un mois, même « next month », n'est jamais
« risk » (à recoller dans le master).

#### Tableau d'ensemble (prompts corrigés)

| Modèle | Fiches (4) | Alertes (2) | Master (8 questions) | Défaut principal |
|---|---|---|---|---|
| Claude Haiku | 4 sans défaut | 2 conformes | 8/8 | le plus court ; avant correction, sautait des suggestions |
| Claude Sonnet | 4 sans défaut | 2 conformes | 8/8 | aucun |
| Claude Opus | 4 sans défaut | 2 conformes | 8/8 | le plus long ; repère les incohérences du prompt |
| Gemini 3.5 | 4 justes | 2 conformes | 8/8 | 2 suggestions sur une ligne (corrigé) |
| ChatGPT | 4 sans défaut | 2 conformes | 7/8 | « next month » pris pour un risque (corrigé) |

Conclusion : avec « le code calcule, l'IA rédige », aucun des 5 modèles n'invente de chiffre. Les écarts restants sont
de forme, et ils venaient surtout de nos prompts. Gemini peut rester le modèle de production. La vérification humaine
(checklist) et le contrôle automatique des chiffres restent en place.

Remarque : dans l'application Gemini (et non AI Studio), l'alerte « Write a short alert email » a été prise pour une
demande d'envoi : Gemini a demandé l'accès à Gmail au lieu d'écrire le texte. Dans Dify, le modèle n'a aucun outil, donc
ce cas ne peut pas arriver ; mais la même IA ne se comporte pas pareil selon l'endroit où elle tourne.

### Limites

- Les réponses Claude ont été produites par des sous-agents qui lisaient les deux messages, pas par l'API avec une
  température fixée : c'est une bonne approximation, pas une mesure exacte.
- Gemini et ChatGPT ont été testés dans leurs applications, avec les cas d'avant la correction 5.
- Les autocontrôles de quelques fiches Gemini et ChatGPT sont raccourcis dans le dépôt ; le reste est recopié tel quel.

### À faire dans Dify après la fusion

Recoller `noeud_code_calcul.py` dans les nœuds « calcul » de A et de C (les deux de C), et
`noeud_code_controle.py` dans A, puis **Publish → Workflow as Tool → Update** pour le master. Dans le master, recoller
la consigne du nœud « Understand the question » (dans `dify/master/delta_flight_iq_master.yml`, champ `instruction`).
