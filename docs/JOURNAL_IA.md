# AI usage log (journal d’usage de l’IA)

> Full day-by-day log of how AI was used and checked for Part 3 and Part 4 of the Delta Air Lines group project (in French). An English summary is Appendix A of the group report.

# Journal d'usage de l'IA – Partie 3 (analyse des données)

Outil : Claude (Anthropic), utilisé comme assistant d'analyse de données. Chaque étape note la demande, ce que l'IA a fait et comment le résultat a été vérifié.

## Étape 1 – 3 novembre 2026 : contrôle et exploration des données

**Demande de Maeva :** « je t'ai mis les données dans bibliothèque > data » ; avancer pas à pas, citer les sources, ne pas halluciner.

**Données :** BTS, *Airline On-Time Statistics and Delay Causes*, transtats.bts.gov/OT_Delay/OT_DelayCause1.asp. Filtre : Delta Air Lines (DL), tous aéroports, janvier 2023 à août 2026. Fichier Airline_Delay_Cause.csv + Download_Column_Definitions.xlsx (définitions officielles des colonnes).

**Ce que l'IA a fait :** script Python (pandas), fichier etape1_exploration.py dans ce dossier.
- Contrôle : 6 268 lignes, une seule compagnie (DL), 44 mois complets, 161 aéroports ; 1 ligne vide (janvier 2023) retirée.
- Agrégats par année, par mois, par cause et par aéroport.

**Vérifications :**
- La somme des 5 causes de retard (minutes) est exactement égale au total des minutes de retard (47 815 549 = 47 815 549).
- Recoupement avec une source externe : juillet 2024 montre 6 053 vols annulés (6,6 % des vols), ce qui correspond à la panne CrowdStrike rapportée par NPR (« plus de 5 000 vols annulés »).

## Étape 1 bis – 3 novembre 2026 : part contrôlable en nombre de vols

**Décision de Maeva :** mesurer la part contrôlable en nombre de vols plutôt qu'en minutes (« ça me paraît plus juste »).

**Ce que l'IA a fait :** recalcul avec les colonnes *_ct (nombre de vols en retard par cause) au lieu des colonnes *_delay (minutes). Script refaire_etape1_colab.py mis à jour.

**Résultat :** 68 % des vols en retard ont une cause contrôlable par Delta (compagnie 38,2 % + avion arrivé en retard 29,7 %) ; 70,5 % en 2023, 65,5 % en 2026.

**Vérification :** la somme des 5 causes (663 752,25) égale le nombre de vols en retard (663 752) à l'arrondi près ; le BTS répartit au prorata les vols qui ont plusieurs causes, d'où des valeurs décimales.

## Étape 2 – 3 novembre 2026 : les 4 graphiques

**Demande de Maeva :** « oui » (validation de la question d'analyse et des 4 graphiques proposés).

**Ce que l'IA a fait :** script etape2_graphiques.py (pandas + matplotlib), 4 images PNG dans le dossier graphiques/ : retards et annulations par mois, vols en retard par cause, 15 premiers aéroports, part contrôlable par année.

**Vérifications :** chaque chiffre affiché sur les graphiques est recalculé par le script à partir du CSV (aucun chiffre saisi à la main). L'IA a relu chaque image pour vérifier qu'aucun texte ne se chevauchait et que les nombres étaient au format français.

## Prompts

Les prompts structurés (un prompt général pour la slide, un prompt par étape) sont dans prompts_partie3.md. Ils ont été rédigés après coup pour décrire la démarche. À tester dans ChatGPT pour vérifier qu'ils retrouvent les mêmes résultats.

## Étape 2 bis – 3 novembre 2026 : graphiques simplifiés aux couleurs de Delta

**Demande de Maeva :** dernier graphique peu compréhensible ; graphiques plus agréables, compréhensibles sans explication, aux couleurs de Delta.

**Ce que l'IA a fait :** couleurs du logo Delta (bleu marine #003268, rouge #E3132C, source : brandpalettes.com), police Inter, noms de villes au lieu des codes d'aéroport. Nouveaux graphiques : retards par année (« 1 vol sur 6 »), retards par mois de l'année, grille « sur 100 vols en retard », 10 premiers aéroports, et en bonus les annulations par mois (panne de juillet 2024). Le graphique à barres empilées, jugé peu clair, a été retiré. Prompts mis à jour en conséquence.

**Vérifications :** tous les chiffres sont recalculés par le script ; chaque image a été relue pour corriger les chevauchements et un format de nombre erroné (« 6 6 % » corrigé en « 6,6 % »).

## Étape 3 – 3 novembre 2026 : démonstration de l'IA générative

**Demande de Maeva :** « étape 3 ».

**Ce que l'IA a fait :** le script etape3_donnees_du_mois.py extrait les chiffres de juillet 2026 et de juillet 2025 (calcul classique). Ces chiffres ont ensuite été donnés à l'IA générative (Claude) avec un prompt structuré, pour qu'elle rédige une note opérationnelle et un message aux passagers. Tout est dans etape3_demo_IA_generative.md.

**Vérifications :** chaque nombre de la note a été comparé aux tableaux d'entrée (aucun chiffre inventé) ; les actions proposées sont signalées comme des suggestions, non prouvées par les données. À refaire dans ChatGPT pour comparer les deux réponses.

## Étape 3 bis – 3 novembre 2026 : test dans ChatGPT

Maeva a lancé prompt_chatgpt_etape3.txt dans ChatGPT. Vérification : tous les chiffres sont exacts, y compris les calculs ajoutés (+0,7 point, +1 point, +941 annulations). Deux phrases vont au-delà des données (capacité, engagement dans le message passagers). Comparaison avec Claude dans etape3_demo_IA_generative.md, section 5.

## Étape 3 ter – 3 novembre 2026 : test dans Gemini

Maeva a lancé le même prompt dans Gemini. Chiffres exacts ; mais « vérification Python » de façade (aucun calcul), aéroports qualifiés à tort de hubs, équipes et engagements inventés. Détail dans etape3_demo_IA_generative.md, section 6.

## Correction – 3 novembre 2026 : le mot « hub » (erreur de Claude)

**Remarque de Maeva :** Claude a aussi parlé de « hubs » dans un graphique, alors que les données ne le disent pas.

**Constat :** le titre du graphique 4 (« Les grands hubs font mieux que New York, Boston et Orlando ») venait des connaissances générales de Claude, pas des données. Il était en plus inexact : d'après Delta (ir.delta.com, Corporate Profile), Boston, New York-JFK et LaGuardia, Los Angeles et Seattle font aussi partie de ses « hubs et marchés clés ».

**Correction :** nouveau titre factuel (« Atlanta, Minneapolis et Salt Lake City font mieux que New York, Boston et Orlando ») ; même correction dans le document de synthèse.

## Prompt amélioré – 3 novembre 2026

prompt_chatgpt_etape3_v2.txt corrige les erreurs observées chez les trois IA : séparation faits / interprétation / suggestions ; interdiction de décrire ce qui n'est pas dans les données (statut d'aéroport, équipes, outils) ; message passagers sans promesse ; interdiction de prétendre avoir vérifié sans montrer le calcul ; autocontrôle final listant les phrases non soutenues par les données. À tester dans ChatGPT et Gemini.

## Étape 3 quater – 3 novembre 2026 : test du prompt v2 dans ChatGPT
Toutes les erreurs de la version 1 ont disparu, et tous les calculs sont justes. En contrepartie, la note est plus prudente et moins concrète. Détail dans etape3_demo_IA_generative.md, section 7.

## Étape 3 quinquies – 3 novembre 2026 : test du prompt v2 dans Gemini
Calculs justes et réellement exécutés ; plus d'invention. Mais l'autocontrôle répond « None » alors que les suggestions sont des interprétations. Détail dans etape3_demo_IA_generative.md, section 8.

## Étape 4 : test de prévision (3 novembre 2026)
- Script : etape4_test_prevision.py (Claude a écrit le code, résultats lus et vérifiés dans la sortie).
- Prévoir chaque mois de 2025 avec la moyenne du même mois en 2023-2024 : erreur moyenne 3,8 points, pas mieux qu'une prévision plate (3,7). Pour 2026 (janv.-août) avec 2023-2025 : 1,7 point contre 2,3. Juillet est bien prévu les deux fois ; décembre 2025 et juin 2026 sont ratés.
- Aéroports (30 plus gros) : corrélation 0,84 entre 2023-2024 et 2025 ; 6 des 10 pires restent dans les 10 pires.
- Correction apportée : « l'été est prévisible donc anticipable » doit être nuancé. Le pic de juillet est prévisible ; le niveau général et certains mois ne le sont pas avec le seul calendrier.

## Étape 5 : plaintes des passagers (3 novembre 2026)
- Claude a lu les 4 rapports ATCR avec pdftotext. Seul le rapport d'octobre 2026 contient des plaintes (août 2026) ; les autres indiquent que la publication est reportée. Les chiffres du tableau 3 ont été recopiés puis recalculés en Python. Le taux pour 100 000 passagers est une approximation, signalée comme telle (passagers d'avril-juin / 3). Détail : etape5_plaintes_passagers.md.

## Étape 6 : précisions demandées par Maeva (3 novembre 2026)
- Définitions ajoutées (BTS) : ce que Delta contrôle (compagnie, avion arrivé en retard par convention) et ne contrôle pas (système aérien national, météo extrême, sécurité). Les définitions des causes viennent de la page BTS « Understanding the Reporting of Causes of Flight Delays and Cancellations », citées de mémoire par Claude, puis vérifiées par Maeva sur bts.gov (texte officiel identique ; précision ajoutée pour la sécurité : équipement en panne, files de plus de 29 minutes).
- Nuance : la part contrôlable est entre 38 % (compagnie seule) et 68 %.
- Nouveau calcul par aéroport : Orlando, Boston, New York ont 36 à 39 % de retards dus au système aérien, contre 22 à 25 % à Atlanta et Salt Lake City. Corrige la piste « projet pilote dans ces aéroports » donnée plus tôt.
- Précision : le fichier couvre le « Delta Air Lines Network » (Delta et ses partenaires régionaux sous marque Delta).

## Étape 7 : hypothèse « avion arrivé en retard = non contrôlé » (choix de Maeva, 3 novembre 2026)
- Maeva a décidé de compter l'« avion arrivé en retard » comme non contrôlé, car le BTS n'en donne pas l'origine. Part contrôlable = carrier_ct / arr_del15 = 38,2 % (au lieu de 68 %). C'est un minimum.
- Tout a été recalculé (etape6_tous_les_chiffres.py) : par année 41,3 / 39,1 / 36,1 / 36,6 % ; été : la compagnie explique 41 % de la hausse, l'effet domino 39 % ; Orlando : 9,1 % des vols retardés par la compagnie contre 4,6 % à Atlanta.
- Le test de l'IA générative (étape 3) date d'avant ce choix : son prompt compte encore l'avion en retard comme contrôlé. C'est signalé dans les slides et le rapport.

## Étape 8 : correction de la part contrôlable (3 novembre 2026)
- Après discussion, le groupe garde la **fourchette de 38 % à 68 %** au lieu du minimum seul (38 %).
- 38 % = cause « compagnie » seule ; 68 % = compagnie + avion arrivé en retard. Le BTS ne dit pas d'où vient le retard du vol précédent, et le fichier ne relie pas un vol au précédent.
- Une estimation intermédiaire (≈ 54 %, en supposant que les retards en cascade ont les mêmes causes que les autres) a été proposée par l'IA puis **rejetée** : elle repose sur une hypothèse que les données ne permettent pas de vérifier.
- Mis à jour : slides FR/EN, rapport FR/EN, graphique des causes (etape2), script de vérification (etape6, qui affiche maintenant minimum et maximum).

## Étape 9 : version condensée (3 novembre 2026)
- Rapport : de 8 à environ 2,5 pages (2 graphiques, 2 tableaux). Plaintes réduites à deux phrases (un seul mois disponible). Ancienne version détaillée gardée par l'IA comme sauvegarde.
- Slides : 9 slides principales ; évolution par année, plaintes et prompt en cinq blocs passés en annexe (A à F).

## Étape 10 : recentrage sur la problématique (4 novembre 2026)
- Demande de Maeva : ne plus utiliser les plaintes des passagers, se concentrer sur les données de retard et un mini-assistant IA.
- Nouvelle analyse : carte 10 aéroports × 12 mois (etape2_graphiques.py, graphique 6). Perturbation récurrente = plus de 25 % de vols en retard chaque année (seuil choisi par le groupe). Résultat : juillet à Orlando, Boston, LaGuardia et JFK, 4 années sur 4.
- Causes par aéroport en juin-juillet : Orlando = compagnie, New York = système aérien, Atlanta = avion arrivé en retard.
- Prototype du mini-assistant : etape7_mini_assistant.py (repérer, expliquer, planifier, informer). Fiches d'exemple dans assistant/. Les étapes 3-4 suivent des règles écrites par le groupe, à valider par un humain.
- Plaintes (étape 5) retirées du rapport et des slides.

## Étape 11 : design final et document d'explication (4 novembre 2026)
- Slides refaites dans un style épuré (Calibri), 5 slides + fichier d'annexes. Slide 4 : légende et exemple pour expliquer la prévision « avec les années passées ».
- etape6_tous_les_chiffres.py complété : carte de la slide 1 (seuils 20 à 28 %), causes d'été par aéroport (slide 3), prévisions de la slide 4. Tous les chiffres revérifiés.
- Document d'explication rédigé avec Claude (Claude Docs), à partir des chiffres recalculés.

## Étape 12 : suivi de chaque avion, météo et FAA (5 novembre 2026)
- **Demande de Maeva :** ajouter à la présentation, au rapport et aux notes les résultats d'une étude complémentaire faite avec Claude : suivi vol par vol des « avions arrivés en retard », météo des aéroports et registres de la FAA.
- **Données ajoutées :** BTS *Marketing Carrier On-Time Performance* (vol par vol, avec le numéro de chaque avion, déc. 2022 à août 2026) ; relevés météo METAR horaires des 161 aéroports (archive IEM ASOS, université d'Iowa) ; FAA OPSNET *Delay By Cause Report* (par jour et par aéroport).
- **Constat sur le travail initial :** le fichier BTS du travail correspond exactement aux vols opérés par Delta elle-même (mainline), vérifié sur les 44 mois. Il ne couvre pas les partenaires régionaux, contrairement à ce que disait le rapport. Le texte a été corrigé.
- **Résultats :**
  - en remontant chaque retard « avion arrivé en retard » au vol précédent du même avion, Delta est à l'origine de 52,8 % des retards, 56,7 % au plus avec le non résolu (3,9 %) ; le système aérien pèse 38,8 % et la météo extrême 4,3 % ;
  - la fourchette passe de 38–68 % à 53–57 % ; l'estimation intermédiaire d'environ 54 %, rejetée à l'étape 8 parce qu'invérifiable, est maintenant mesurée vol par vol ;
  - 42,3 % des minutes « système aérien » tombent par orage ou nuages bas (sur 17,9 % des vols) ; la FAA donne 43,3 % par une méthode indépendante.
- **Vérifications :** les chiffres ont été recalculés deux fois depuis le tableau `donnees_suivi_avions/delta_monthly_airport_full.csv` (script `etape8_suivi_des_avions.py`, 4 tests unitaires). Les 9 tests du pipeline d'origine passent.
- **Mis à jour :** slide 2 refaite sur le modèle fourni par Maeva (deux barres avant/après et trois chiffres), notes des slides 2, 3 et 5 ; annexes A, B, F, nouvelle annexe K (météo), sources passées en annexe L ; rapport FR/EN (section 3.1 périmètre, section 3.3 nouveau tableau 2 et paragraphe météo, synthèse, limites, sources). Les anciennes versions sont dans `archives/avant_suivi_avions/`.
- **Pas changé :** le prototype du mini-assistant (etape7) travaille toujours sur le fichier mensuel, d'où « 37 à 62 % » pour Orlando en juillet ; en suivant chaque avion, c'est 48 à 52 %. Les deux chiffres sont donnés dans le rapport.
- **Code mis à jour (même jour) :** etape7_mini_assistant.py lit `donnees_suivi_avions/` s'il est présent. Il donne alors la part contrôlée en suivant chaque avion (Orlando en juillet : 48 à 52 %), la part de mauvais temps dans le retard « système aérien », et ajoute une réponse « alerte orages » quand elle dépasse 50 %. Les fiches du dossier assistant ont été regénérées. etape6_tous_les_chiffres.py a un dernier bloc qui revérifie les chiffres de la slide 2, des annexes F et K et des slides 3 et 5. Les slides de code ont été mises à jour : 4 pages pour etape6, 5 pour etape7, la présentation passe à 14 slides.
- **Slides 3 et 5 :** à Orlando, réponse « équipages de réserve et alerte orages » ; carte de l'assistant : 48 à 52 % (vol par vol).

## Étape 13 : trois niveaux de perturbation (5 novembre 2026)
- **Remarque de Maeva :** la fiche « Orlando en décembre » disait « pas de plan saisonnier », alors que décembre dépasse 25 % deux années sur trois (14,3 %, 25,5 %, 30,5 %).
- **Décision :** trois niveaux au lieu de deux. Récurrente : au-dessus de 25 % chaque année (4 cas, inchangé). À risque : les deux dernières années de suite, ou la majorité des années (6 cas : Orlando en janvier, mars, juin, août et décembre, LaGuardia en mars). Ponctuelle : une seule année (27 cas).
- **Mis à jour :** etape7 (classement et plan léger pour « à risque »), etape6 (affiche les trois niveaux), fiches du dossier assistant, annexe C de la prez, tableau des définitions et section 3.5 du rapport, zip Colab.

## Étape 14 : test du prompt 2 dans Claude (5 novembre 2026)
- Maeva a testé le prompt 2 (prompt_chatgpt_etape3_v2.txt) dans une nouvelle conversation Claude.
- **Résultat :** tous les chiffres et calculs sont justes (vérifiés un par un), aucune phrase inventée, message aux passagers sans promesse. L'autocontrôle (b) signale honnêtement les deux suggestions et un jugement (« BOS à surveiller ») comme non tirés des données, contrairement au « None » de Gemini.
- **Mis à jour :** annexe D (case « Claude, avec le prompt 2 ») dans la prez et le fichier d'annexes, FR et EN.

## Étape 15 : messages aux passagers plus chaleureux (5 novembre 2026)
- **Demande de Maeva :** des messages plus agréables pour les passagers (excuses, ton plus humain).
- **Changement dans etape7_mini_assistant.py :** ton soutenu de compagnie (« Madame, Monsieur », « Dear Customer »), remerciement dans les messages préventifs, excuses dans le message envoyé quand un retard est confirmé, nom de la ville au lieu du code. La météo n'est citée que si plus de la moitié du retard « système aérien » tombe par mauvais temps (Orlando en juillet : oui ; en décembre : non, 47 %).
- **Vérification des hypothèses de Maeva :** à Orlando, le nombre de vols Delta ne suit pas vraiment les retards (décembre a beaucoup de vols mais un taux de retard moyen ; juillet a un nombre de vols moyen mais le taux le plus haut). La météo extrême de décembre est faible partout, même dans les aéroports du nord : la neige pèse surtout en janvier. Les vacances ne sont donc pas citées dans les messages, faute de preuve dans les données.
- **Mis à jour :** fiches du dossier assistant, slide 5, annexes B et C (FR et EN), colab_partie3.zip.

## Étape 16 : prompt 3 avec toutes les données (5 novembre 2026)
- **Pourquoi :** le prompt 2 avait été testé avec les parts contrôlables du fichier mensuel, avant le suivi des avions. Maeva veut refaire le test avec toutes les données.
- **prompt_chatgpt_etape3_v3.txt :** mêmes cinq blocs que le prompt 2. Données ajoutées : causes après suivi de chaque avion (réseau et 5 aéroports, juillet 2026 et 2025), fourchette contrôlée par Delta, part de mauvais temps dans le retard « système aérien », niveau de perturbation (récurrente, à risque, ponctuelle). Règles d'interprétation adaptées aux fourchettes, ton soutenu pour le message aux passagers.
- **Chiffres recalculés** depuis donnees_suivi_avions/delta_monthly_airport_full.csv (mainline) et Airline_Delay_Cause.csv. Avec le suivi, Boston passe de 50 % à 36-39 % contrôlés (surtout externe), Orlando et Austin deviennent « mixtes ».
- **À faire :** tester le prompt 3 sur ChatGPT, Gemini et Claude, puis mettre à jour les annexes D et E.
- **Résultats du test (5 novembre 2026, détail dans tests_prompt3/) :** ChatGPT : calculs justes, mais désigne le système aérien (41,7 %) comme plus grande cause au lieu de Delta (48,3 %), erreur répétée dans son autocontrôle. Gemini : calculs justes, « météo d'été » généralisée aux cinq aéroports dans le message aux passagers, autocontrôle « None ». Claude : tout juste, autocontrôle honnête, remarque que la règle « plus grande part » ignore la tendance.
- **Mis à jour :** annexe D (ligne « Avec le prompt 3 », bandeau, notes), annexe E (prompt 3, texte complet slide 16), rapport 3.5 (une phrase), FR et EN.

## Étape 17 : option « prompt » du mini-assistant (5 novembre 2026)
- **Pourquoi :** permettre de faire soi-même les 4 étapes code → prompt → IA → humain.
- **etape7_mini_assistant.py :** nouvel argument `prompt` (ex. `MCO 7 prompt`) qui écrit, au lieu de la fiche, un prompt en anglais avec les chiffres calculés (mêmes blocs que le prompt 3). Fiches inchangées (vérifié). Tests : tests/test_etape7_prompt.py (2 tests, passent).
- **Étape 4 :** liste de contrôle assistant/verifier_reponse_IA.md, aussi dans mini_assistant_Delta.zip.
- **Mis à jour :** annexe B (5 slides de code, prez à 18 slides), colab_partie3.zip, mini_assistant_Delta.zip.

## Étape 18 : test complet des 4 étapes avec Claude (5 novembre 2026)
- Maeva a fait les 4 étapes pour Orlando en juillet (option `prompt`, puis Claude).
- **Résultat :** chiffres et calculs justes, niveau, contrôlabilité et météo conformes, aucune invention, message sans statistique ni promesse. Claude a repéré une incohérence : « 8,8 − 5,4 = 3,4 » alors que la fiche affichait +3,3 (écart calculé sur les valeurs non arrondies).
- **Correction :** etape7 affiche maintenant l'écart entre les valeurs arrondies (+3,4). Fiches, annexes B et C, tableau du rapport (Orlando juillet), zips mis à jour. Bon exemple de l'étape 4 : la relecture a amélioré le code lui-même.

## Étape 19 : test de l'imprévu (5 novembre 2026)
- Prompt du mini-assistant (MCO juillet) + événement simulé : arrêt des arrivées FAA jusqu'à 17 h (orages), application Fly Delta lente. Détail dans tests_prompt3/test_imprevu.md.
- Claude : note et message adaptés. ChatGPT : message seulement. Gemini : meilleur message, mais soustraction fausse et autocontrôle « None ». Claude et ChatGPT ajoutent une date tirée de leur horloge.
- Ligne « Imprévu » ajoutée à l'annexe D (FR et EN).

## Étape 20 : le code de vérification couvre tous les chiffres (5 novembre 2026)
- Question : etape6 recalcule-t-il tout, y compris les données ajoutées (suivi des avions, météo) ?
- Oui pour les slides 1 à 5 et le rapport : il lit Airline_Delay_Cause.csv et donnees_suivi_avions/. Seuls les chiffres FAA (43,3 %, 5,6 %) sont des constantes de l'étude complète (données brutes FAA non incluses).
- Ajouté : Orlando décembre (annexe C, 49,0 à 52,2 %), minutes par vol orage/beau temps (slide 2, 14 min contre 2), et tous les chiffres du prompt 3 (annexes D et E). Tout correspond.
- Annexe A passe à 4 slides (présentation : 19 slides). colab_partie3.zip reconstruit.

## Étape 21 : le mini-assistant dans Dify (5 novembre 2026)
- Demande : relier l'IA directement au code, dans Dify.
- Dify ne peut pas lancer pandas sur le fichier BTS : etape9_export_dify.py lance etape7 pour les 161 aéroports et les 12 mois et garde sa sortie (fiche FR et bloc DATA du prompt), un fichier par aéroport.
- Workflow Dify : Début (fichier + mois) → Extracteur de documents → Code (noeud_code.py) → LLM → Fin. Un test vérifie que le nœud Code redonne exactement la fiche et le prompt de etape7.
- Bug corrigé dans etape7 : West Palm Beach (PBI) plantait car le nom de l'aéroport manquait sur une ligne du fichier BTS.
- Livrable : dify_mini_assistant_Delta.zip (mode d'emploi FR et EN).

## Étape 22 : tous les calculs dans Dify (6 novembre 2026)
- Demande : que l'analyse se fasse dans Dify, à partir des CSV que les managers ont (BTS + suivi des avions et météo), sans fichiers préparés en amont.
- noeud_code_calcul.py : etape7 réécrit sans pandas (bibliothèque standard seulement), à coller dans le nœud Code. Lit le CSV brut ou le tableau Markdown que rend l'Extracteur de documents.
- Workflow : Début (2 fichiers, aéroport, mois, langue) → 2 Extracteurs de documents → Code → LLM → Fin.
- Vérification sur 1 812 aéroports × mois : 1 809 identiques à etape7 ; 3 cas à un chiffre près au dernier arrondi (somme exacte contre somme pandas).
- Bug corrigé dans etape7 : l'écart affiché utilisait l'arrondi de numpy, qui pouvait différer de l'affichage (ATW juin : 14,3 − 8,4 affiché +6,0 au lieu de +5,9). Fiches des slides inchangées.
- etape7 lit maintenant la période dans le fichier au lieu de l'écrire en dur.
- Limite : le suivi vol par vol (5,7 millions de vols en Parquet + météo horaire) reste en amont, trop lourd pour Dify.

## Étape 23 : la chaîne de données qui fabrique le fichier de suivi (6 novembre 2026)
- Décision : garder Dify pour l'analyse et la rédaction ; le fichier de suivi des avions (delta_monthly_airport_full.csv) reste fabriqué en amont, car le suivi porte sur 5,7 millions de vols (trop lourd pour Dify).
- chaine_donnees_Delta.zip : les scripts de l'étude complète (téléchargement BTS et météo, suivi des avions, météo, FAA) + construire_suivi_mensuel.py, la dernière étape qui manquait.
- Vérifié : relancée sur les données brutes de l'étude, la chaîne redonne le fichier à l'identique (15 500 lignes, toutes les colonnes). 12 tests passent.
- Rapport FR et EN : paragraphe « Dans Dify, de bout en bout » ajouté en 3.5 (toujours 5 pages).

## Étape 24 : imprévus automatiques dans Dify (6 novembre 2026)
- Idée de Maeva : appeler des API plutôt que des fichiers. Les API ne remplacent pas l'historique (le BTS n'a pas d'API et c'est la seule source des causes), mais elles donnent l'imprévu du jour.
- Ajout au workflow Dify : nœud Code OACI (MCO → KMCO), requêtes HTTP vers aviationweather.gov (prévisions TAF) et nasstatus.faa.gov (arrêts au sol, retards, fermetures), nœud Code « imprévu » qui en tire un texte pour l'IA (orage, plafond bas, visibilité, neige ; programmes FAA de l'aéroport).
- Tests sur des réponses d'exemple au format réel ; les API n'ont pas pu être appelées depuis l'environnement de Claude (sites bloqués), à tester dans Dify.
- Périmètre rappelé : vols intérieurs opérés par Delta (mainline), pas d'international.

## Étape 25 : premier test complet dans Dify et garde sur le mois (6 novembre 2026)
- Test de Maeva (tests_prompt3/test_dify_2.md) : le workflow complet tourne (calculs, API, IA). Défauts vus : l'IA mélangeait la fiche de juillet et la météo du jour, mettait des statistiques dans le message aux passagers, restait vague dans les suggestions et appelait 25,2 % « le seuil ».
- Corrigé : le nœud « imprévu » reçoit aussi le mois de la fiche. Si ce n'est pas le mois en cours, il dit à l'IA de ne pas parler des conditions du jour (le résumé en français le signale au manager). 18 tests passent.
- Reste : Gemini 3.5 Flash-Lite suit mal les consignes d'écriture ; un modèle plus fort est conseillé.
- Question de Maeva : une base de connaissances (Knowledge) à la place des fichiers ? Non pour les calculs (elle ne renvoie que des morceaux de texte). Proposé à la place : héberger une fois les fichiers allégés (550 Ko et 350 Ko) sur un dépôt GitHub public, lus par des nœuds Requête HTTP.

## Étape 26 : note pour Aya et prompt resserré dans Dify (6 novembre 2026)
- Note pour Aya (FR et EN, Claude Doc) : ce que fait le mini-assistant, un schéma et un tableau des 10 nœuds Dify, les données et API, les tests.
- Prompt de Dify, version 2 : les chiffres (bloc DATA) restent ceux du prompt 3 ; les consignes changent pour corriger le premier test.
  - Seuil : 25 % ; la moyenne du réseau (25,2 % pour MCO juillet) n'est qu'un point de comparaison.
  - Suggestions : 2 actions choisies dans la liste du groupe (celles de la fiche), avec le moment et le chiffre visé.
  - Message aux passagers : l'IA part du message validé de la fiche, sans chiffres, et ne l'adapte que s'il y a un imprévu aujourd'hui.
  - L'IA répond dans la langue choisie ; l'autocontrôle doit lister les suggestions comme des recommandations.
  - Nouveau message Système du nœud LLM.
- Tests : la fiche et les chiffres restent identiques à etape7 ; 20 tests passent ; le nœud tourne sur les 161 aéroports × 12 mois × 2 langues sans erreur. Le nouveau prompt n'a pas encore été essayé dans Dify.
- Coût de Claude dans Dify (question de Maeva) : clé API payante à part de l'abonnement ; environ 3 à 5 centimes par fiche avec Sonnet.

## Étape 27 : alertes automatiques et données qui arrivent seules (6 novembre 2026)
- Demande : un mail au manager les jours de risque météo, un mail le 1er de chaque mois pour préparer la suite, et des données qui arrivent sans téléchargement à la main.
- Recherche des délais : programme des vols quasi définitif environ 100 jours avant (American), recrutement du personnel au sol 3 à 4 mois avant, créneaux FAA de l'été à rendre en octobre, plannings des pilotes vers le 15 du mois précédent, données BTS publiées environ 2 mois après.
- Choix : la fiche du mois M+3 envoyée le 1er de chaque mois, le bilan annuel (mois = 0) en octobre, une alerte chaque matin seulement en cas de risque (prévision à 7 jours de api.weather.gov ajoutée).
- Données : le fichier des causes du BTS est refait à partir des vols (téléchargeables par script) ; mêmes valeurs que le fichier du BTS, même fiche pour 2 092 des 2 093 combinaisons. Un dépôt GitHub public met tout à jour le 20 de chaque mois (GitHub Actions, gratuit) ; Dify lit les fichiers à leur adresse.
- Correction : Kalispell (FCA) a le code OACI KGPI, pas KFCA ; West Palm Beach s'appelle DJT à la FAA.
- Livrables : depot_github_mini_assistant_delta.zip (dépôt prêt à envoyer, guide Dify, partie « ce qui ne va jamais sur GitHub »), zips Dify et chaîne de données mis à jour. 30 + 27 + 14 tests passent. Non testé en vrai : les workflows GitHub et Dify, les sites étant bloqués depuis l'environnement de Claude.

## Étape 28 : mise en ligne et premiers mails (7 au 12 novembre 2026)
- Dépôt public github.com/mmauviel/mini-assistant-delta en ligne. GitHub Actions tourne le 20 de chaque mois : il télécharge les vols du BTS et la météo METAR, refait les 2 fichiers CSV et les publie. Dify lit ces fichiers à leur adresse.
- Rien de secret sur GitHub : le mot de passe Gmail, la clé du modèle et l'adresse du responsable restent dans Dify.
- Les trois workflows Dify ont un nom :
  - A Fiche à la demande (pas de mail) ;
  - B Alerte du matin (chaque jour à 6 h, `0 6 * * *`) ;
  - C Fiche du 1er (le 1er du mois à 7 h, `0 7 1 * *`).
- Modèle : Gemini, avec 10 nouvelles tentatives espacées de 5 secondes en cas d'erreur.
- Corrections fusionnées le 12 novembre :
  - PR #1 : mails cohérents. Chaque ligne météo de l'alerte cite sa source (TAF ou NWS), un orage seulement probable est écrit « possible », les périodes passées sont retirées, et le mail du 1er garde les suggestions.
  - PR #2 : mails aux couleurs de la charte Delta.
  - PR #3 : fiche limitée à 5 faits, sans le mot « quoting ».
  - PR #4 : nœud « mail » corrigé (Dify n'accepte que des variables).
- Test de Maeva : les 3 workflows sont mis à jour dans Dify et les mails arrivent bien. Le code à coller est dans dify_a_coller/.
- Erreur de Claude : il a dit que la PR #1 n'était pas fusionnée alors qu'elle l'était. Corrigé après vérification sur GitHub.

## Étape 29 : présentations FR et EN mises à jour pour le mini-assistant (12 novembre 2026)
- Présentation principale réduite à 7 slides :
  - slide 6 : le chemin des données, de GitHub à Dify puis au responsable de l'aéroport, avec la règle « le code calcule, l'IA rédige, un humain valide » ;
  - slide 7 : extraits lisibles des mails reçus (Alerte du matin et Fiche du 1er) ;
  - le mini-assistant est réglé sur Orlando (MCO).
- Toutes les annexes passent dans le fichier _annexes (16 slides) : A à E, F météo, G les trois workflows étape par étape, H sources.
- La Fiche à la demande marche pour n'importe lequel des 161 aéroports (code à 3 lettres) ; l'annexe G le dit. B et C restent sur MCO, il suffit de changer la variable `aeroport` pour en suivre un autre.
- Document d'explication pour le groupe (Claude Doc) : toutes les étapes, de la récupération des données à l'envoi des mails, avec les sigles expliqués entre parenthèses.
- Description courte de chaque workflow, en français, à mettre dans Dify.
- Anciennes versions : archives/avant_maj_mini_assistant/.

## Étape 30 : stratégie réécrite autour du vrai programme (14 novembre 2026)
- Le texte du groupe (DelayRadar, SmartNotify, Delta Flight IQ) est réécrit dans l'ordre : ce que montrent les données, les problèmes de Delta, ce que fait le programme (Delta Flight IQ = le mini-assistant Dify), comment le copier pour un autre aéroport, puis la feuille de route.
- Règle de Maeva : à l'oral on vend le produit, mais sans mentir. Ce que le programme ne fait pas (probabilité par vol, niveaux 70/30, alertes en temps réel, envoi aux passagers) reste dans la feuille de route.
- Fichiers : strategie/ (FR et EN, avec une annexe « comment on l'a construit ») et une fiche des différences entre le texte et le programme.

## Étape 31 : texte « Delta Flight IQ » du rapport vérifié (15 novembre 2026)
- Claude a comparé le texte de la partie 4 du rapport aux workflows réels et a corrigé ce qui ne correspondait pas. Version corrigée : rapport/Partie4_Flight_IQ_EN_corrections_ajouts (Word et PDF), et sa traduction FR.

## Étape 32 : master « Delta Flight IQ » et nouvelles fonctions (15 novembre 2026)
- Un chat (Chatflow) sert de point d'entrée unique. Le manager pose sa question en anglais, une IA en extrait l'aéroport et le mois, puis un nœud Code sans IA vérifie l'aéroport (161 codes) et le mois (0 à 12) et appelle le bon outil : A pour une fiche ou le bilan annuel, « B. Risk check » (copie de l'Alerte du matin, sans mail) pour un risque à 7 jours. Testé dans Dify par Maeva.
- Contrôle automatique des chiffres : un nœud Code relit la note de l'IA et signale tout nombre absent des données. Le chat n'affiche que l'interprétation et les suggestions de l'IA.
- Coût des retards : minutes de retard à l'arrivée × 98,41 $ par minute (Airlines for America, 2025), calculé par le code. Orlando en juillet : environ 4,9 M$ par an.
- La Fiche du 1er envoie aussi le calendrier de l'année le 1er octobre (deuxième branche), avec le coût par mois.
- PR #5 à #10 fusionnées. Piège Dify noté : après une modification de A, il faut Publier puis Workflow as Tool → Update, sinon le master garde l'ancienne version.

## Étape 33 : comparaison de 5 IA sur les prompts de Dify (15 novembre 2026)
- 7 cas réels (4 fiches, 2 alertes, 8 questions du master) et une note automatique, dans le dépôt (dify/evaluation/).
- Claude Haiku, Sonnet et Opus, Gemini 3.5 et ChatGPT : aucun n'invente de chiffre. Les défauts venaient surtout de nos prompts (une règle impossible à suivre, un exemple de calcul faux, une définition de « one-off » incomplète, de faux chiffres inventés repérés sur les titres en gras). Tout est corrigé (PR #11), 12 fiches sur 12 sans défaut ensuite.
- Gemini : 2 suggestions sur une seule ligne (corrigé). ChatGPT : « next month » pris pour un risque (corrigé). Gemini 3.5 reste le modèle de production.
- Dans l'application Gemini (pas AI Studio), l'alerte a été prise pour une demande d'envoi par Gmail.
- Erreur de Claude : il avait appelé le modèle testé « Gemini 2.5 » alors que c'était Gemini 3.5. Corrigé (PR #12).
- Tableau final : docs/COMPARAISON_IA.md. Paragraphe ajouté en 4.5 du rapport (EN et FR).

## Étape 34 : Drive du groupe mis à jour (15 novembre 2026)
- Dossier Dify : les 5 nouvelles captures (A, B Alerte du matin, B Risk check, C, master) remplacent les 3 du 12 novembre, gardées dans « Anciennes captures ». Guide Dify mis à jour.
- Les fichiers de code du Drive sont retirés : Claude a vérifié que chacun est sur GitHub, à l'octet près, dans la même version ou une plus récente.
- Fiche pour le groupe mise à jour avec les ajouts du 15 novembre, et nouveau dossier Images avec toutes les captures et tous les graphiques.
