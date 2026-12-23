# The mini-assistant in Dify, with the data from GitHub and the automatic e-mails / Le mini-assistant dans Dify, avec les données de GitHub et les mails automatiques

**[English](#english) · [Français](#français)**

<a id="english"></a>
## English

Three workflows, all in https://cloud.dify.ai:

| Workflow | When | What the manager receives |
| --- | --- | --- |
| **A. On-demand briefing** (Fiche à la demande) | When the manager runs it | The briefing for a month (or the yearly review with mois = 0) and the AI note |
| **B. Morning alert** (Alerte du matin) | Every day at 6 a.m. | An e-mail **only** if there is a risk: thunderstorm, snow, ice or fog within 7 days, FAA programme |
| **C. Monthly briefing** (Fiche du 1er) | On the 1st of each month at 7 a.m. | The briefing for the month 3 months ahead (on 1 April: July). In October, also the yearly review for the following year |

Why these lead times: the flight schedule is almost final about 100 days before; summer ground staff are hired 3 to 4 months before; the FAA summer slot file is due in October; pilots' monthly rosters come out around the 15th of the previous month.

Everything the manager sees (briefing, AI note, alerts, e-mails) comes out in **English** by default; for French, set `langue` = `fr`. Settings names are given in English, with the French name of Dify's interface in parentheses where useful. Replace `<account>` with your GitHub account name.

### 1. Once only: the settings

1. **The sending address.** Create a Gmail address reserved for the project (not your personal address). Turn on 2-step verification, then create an **app password** (Google account → Security → App passwords). Gmail refuses sending with the normal password.
2. **The Email plugin.** Dify → **Plugins** → Marketplace → "Email" (publisher langgenius) → Install. In its authorisation: server `smtp.gmail.com`, port `587`, STARTTLS encryption, username = the project's Gmail address, password = the app password. This information stays in Dify, never on GitHub.
3. **The model.** Dify → Settings → **Model Provider**: the Gemini key (free) or Claude key (paid). We use Gemini 3.5: our first prompt was too loose for it, so the current prompts were tightened after that test.

### 2. The data addresses

The two HTTP requests of each workflow use:
- BTS: `https://raw.githubusercontent.com/<account>/mini-assistant-delta/main/donnees/Airline_Delay_Cause.csv`
- Tracking: `https://raw.githubusercontent.com/<account>/mini-assistant-delta/main/donnees/suivi_mainline.csv`

The files are about 540 KB and 350 KB, under Dify's HTTP request limit. They are updated by GitHub on the 20th of each month.

### 3. Workflow A: on-demand briefing

We start from the existing workflow (see the instructions in the zip), with two changes.

1. **Start**: keep `aeroport`, `mois` and `langue` (`en` for English). Delete `fichier_bts` and `fichier_suivi`. `mois` can be 0: the yearly review of the 12 months.
2. Replace the two **Document Extractors** with two **HTTP Requests**, GET method, with the addresses of part 2. In **Error Handling** (Gestion des erreurs), leave "None": if GitHub does not answer, a stop is better than an empty briefing.
3. **"calcul" Code node**: `bts` = `HTTP BTS / body`, `suivi` = `HTTP suivi / body`. The rest does not change.
4. **Update the code**: paste the versions from this folder into the Code nodes (`noeud_code_calcul.py`, `noeud_code_imprevu.py`, `noeud_code_icao.py`). In the **LLM**, System message: `You write short operational briefings for Delta Air Lines managers. Use only the numbers in DATA. Follow the format and the rules exactly. When something is not in DATA, leave it out.` Declare their outputs (Output Variables, all String): OACI = `aeroport`, `icao`, `lat`, `lon`; imprévu = `imprevu`, `resume`, `alerte`; calcul = `fiche`, `prompt`. In the "imprévu" Code node, connect the input `mois` (Number) to `Start / mois`: for a month other than the current month, the AI does not receive today's weather. An undeclared output gives the error "Not all output parameters are validated". Signs that the old code is still there: a note in English when `langue` = `fr`, a "SELF-CHECK" part when `langue` = `fr`, numbers in the passenger message, the same suggestion written twice, a percentage at the end of a suggestion for a "Normal month", or the sentence "There is no TODAY'S EVENT block".

### 4. Workflow B: morning alert

Create a new workflow: **Studio** → **Create from Blank** (Créer depuis zéro) → **Workflow**.

1. Delete the Start node, then add a **Schedule Trigger** (right click → Add node → Start → **Schedule Trigger**): every day at 6 a.m., or the expression `0 6 * * *`. Check the time zone shown in the next 5 runs.
2. **Environment variables** (ENV button at the top of the workflow):
   - `aeroport`: type String, value `MCO`;
   - `email_manager`: type **Secret**, the manager's address.
3. The live-event nodes, as in the zip instructions: **"OACI" Code** (input `aeroport` = the environment variable `aeroport`), **"météo" HTTP Request** (weather), **"FAA" HTTP Request**, **"points" HTTP Request**, **"lien prévision" Code** (forecast link), **"prévision 7 jours" HTTP Request** (7-day forecast). For the four requests: Error Handling → Default value.
4. **"imprévu" Code node**: `aeroport`, `taf`, `faa`, `prevision` as in the zip. Do not connect `langue`: the summary comes out in English. Do **not** connect `mois`: without a month, the node describes today and the next 7 days. Outputs (String) `imprevu`, `resume`, `alerte`, `evenements`. `evenements` sorts the facts for the e-mail (see `docs/ALERTE_DU_MATIN.md`): if it is not declared, Dify shows "Not all output parameters are validated".
5. **IF/ELSE** (SI/SINON): `imprévu / alerte` **is** `oui`.
6. IF branch: **LLM** node "alerte". System: `You write short operational alerts for Delta Air Lines managers. Use only the facts given. When something is not given, leave it out.` User: the text below; in place of `{{imprevu}}`, insert the variable `imprévu / imprevu` (type `/`). Check that it appears in blue: without it, the model invents (airport, snow…). The e-mail comes out in English.

   The two weather forecasts do not say the same thing, and that is normal: the **airport forecast** (TAF, aviationweather.gov) only covers the next 24 to 30 hours, but it is precise; the **area forecast** (US National Weather Service, NWS) covers 7 days, in 12-hour periods, with a probability. The "imprévu" node names each line after its source, writes "possible" when the NWS says "Chance" (30 to 50%), adds "not confirmed" when the TAF covers the same period without reporting anything, and ignores periods already past.

   ```
   Write one sentence in English (25 words maximum) for the manager of the Delta Air Lines station named in the BLOCK below:
   the main risk and its day.
   Use only the BLOCK. If the BLOCK says the risk is "possible" or "not confirmed", say it in the sentence.
   No hour, no percentage and no action: the email already lists the time windows and the actions.
   If the BLOCK reports no risk, write only: "No risk reported for today and the next 7 days."
   If the BLOCK is empty, write only: "Data unavailable: no alert."

   BLOCK:
   {{imprevu}}
   ```
   The LLM now writes only one sentence: the risk level, the list of time slots and the actions come from the code (no number can be invented).
7. **"mail" Code node** (Python 3), after the LLM: paste `noeud_code_mail.py`. Inputs (String): `aeroport` = `OACI / aeroport`; `ia` = `LLM / text`; `evenements` = `imprévu / evenements`. (The old input `donnees` = `imprévu / resume` can be deleted: with `evenements`, it is no longer used.) Outputs (String): `html`, `texte`, `apercu`. No `genre` input: without a briefing, the node knows it is the alert. It dresses the e-mail in the Delta brand colours (see part 7) without changing the text.
8. **Email** node (plugin tool): recipient = the environment variable `email_manager`; subject = `Weather and FAA alert ` followed by the variable `OACI / aeroport`; content = `mail / html`, **alone**, with no other text or variable (if the e-mail arrives without layout, the content is still `LLM / text` or `imprévu / resume`); **Convert to HTML** (Convertir en HTML) = **on**.
9. Connect the ELSE branch directly to an **End** node: on calm days, no e-mail.
10. **Publish**: the trigger only runs once the workflow is published. To test without waiting for 6 a.m.: on the trigger, **Run this step** (Exécuter cette étape).

### 5. Workflow C: monthly briefing

1. **Schedule Trigger**: monthly, on the 1st at 7 a.m., or `0 7 1 * *`.
2. **Environment variables**: `aeroport` (String) and `email_manager` (Secret), as for B.
3. **"rappel" Code node** (reminder, Python 3): input `aeroport` = environment variable `aeroport`; paste `noeud_code_rappel.py`; outputs `mois_cible` (Number), `mois_annuel` (Number), `annuel` (String), `objet` (String), `message` (String).
4. **"BTS" HTTP Request** and **"suivi" HTTP Request**: the addresses of part 2.
5. **"calcul" Code node**: paste `noeud_code_calcul.py` (the latest version in the repository: each Code node keeps its own copy, the one in workflow A does not update the one in C); inputs `bts` = `HTTP BTS / body`, `suivi` = `HTTP suivi / body`, `aeroport` = environment variable, `mois` = `rappel / mois_cible`. Do not connect `langue`: the briefing comes out in English. Outputs `fiche` and `prompt`.
6. **LLM**: the same System message as in workflow A; User = `calcul / prompt`. No live-event block: the month is 3 months ahead.
7. **"mail" Code node** (Python 3): paste `noeud_code_mail.py`. Inputs (String): `aeroport` = environment variable; `intro` = `rappel / message`; `fiche` = `calcul / fiche`; `ia` = `LLM / text`. Outputs (String): `html`, `texte`, `apercu`.
8. **Email**: recipient `email_manager`; subject = `rappel / objet`; content = `mail / html`; **Convert to HTML** = **on**.
9. **In October, the yearly review**: after the Email, an **IF/ELSE** on `rappel / annuel` **is** `oui`. IF branch: a second **"calcul" Code node** (same code; `mois` = `rappel / mois_annuel`), a second **LLM** (User = its `prompt`), a second **"mail" Code node** (`aeroport`, `fiche` = the `fiche` of the second calculation, `ia` = the text of the second LLM, no `intro`) and a second **Email** (subject `Yearly calendar`, content = its `html`, Convert to HTML on). Both branches end on **End**.
10. **Publish**.

### 6. Before the presentation

- Run A for MCO, month 7: the briefing must be identical to the previous one (same numbers).
- Run B with "Run this step" on the trigger. On calm days, nothing arrives: that is normal. To see an e-mail, temporarily change the condition to `alerte` **is not empty**, run, then set it back to **is** `oui`.
- If a Headers field refuses the text: **Import from cURL** with `curl -H "User-Agent: mini-assistant-delta (projet etudiant)" "https://api.weather.gov/x"`, then put back the URL with the variables.
- Run C the same way: an e-mail with the briefing for the month 3 months ahead.
- Check each AI note with `verifier_reponse_IA.md`.

### 7. E-mail layout (Delta brand guidelines)

The "mail" node does not change a single word: it takes the briefing, the AI note, the alert and the live data, and formats them.

- **Brand guidelines**: Delta Blue (`#003366`) banner with the white logo at top left (dark background, so reversed logo, with the required clear space), Delta Red (`#C01933`) rule, white text on coloured backgrounds, tertiary colours only as small touches (month level).
- **At the top**: what to remember. Briefing: the level (Normal month, At-risk, Recurring…), the rate of the latest year and the next step. Alert: the colour-coded risk level (High / Medium / Low), the live FAA status, one single list of time slots (local time and UTC, source on each line) and the actions to tick, tied to the time slots (see `docs/ALERTE_DU_MATIN.md`).
- **Briefing**: rates per year as bars (red above the 25% threshold), causes in a table (difference in red if it rises, in green if it falls), the passenger message as a quote, the AI note in an orange "to check" box.
- **Mailboxes**: tables and inline styles, 600 px wide, readable on a phone; designed for Gmail, Outlook and Apple Mail. The logo is an image from the repository (`dify/mail/delta_logo_white.png`): if the mailbox blocks images, the word DELTA is shown instead.
- **Text version**: the `texte` output is the same e-mail without layout (readable in Dify's log). The Email plugin puts the content as is in the text part of the e-mail, here the HTML code: only the rare "text only" mailboxes would see it. For a plain-text e-mail, set `mail / texte` as the content and turn off Convert to HTML.
- **Footer**: it states that this is a student project, not an official communication from Delta Air Lines.

### 8. The master workflow "Delta Flight IQ"

A Chatflow where the manager asks their question ("Brief me on MCO for July", "Any FAA risk at ATL today?") and which calls A or a copy of B without e-mail. Setup: `docs/MASTER_WORKFLOW.md`.

### What stays private

The manager's address, the Gmail app password and the model key stay in Dify (Secret variable, plugin authorisation, Model Provider). Do not export the workflow (DSL) into the GitHub repository (the master template, `dify/master/delta_flight_iq_master.yml`, is written by a script, not exported).

---

<a id="français"></a>
## Français

Trois workflows, tous dans https://cloud.dify.ai :

| Workflow | Quand | Ce que reçoit le manager |
| --- | --- | --- |
| **A. Fiche à la demande** | Quand le manager le lance | La fiche d'un mois (ou le bilan annuel avec mois = 0) et la note de l'IA |
| **B. Alerte du matin** | Tous les jours à 6 h | Un mail **seulement** s'il y a un risque : orage, neige, verglas ou brouillard dans les 7 jours, programme de la FAA |
| **C. Fiche du 1er** | Le 1er de chaque mois à 7 h | La fiche du mois qui arrive dans 3 mois (le 1er avril : juillet). En octobre, aussi le bilan annuel de l'année suivante |

Pourquoi ces délais : le programme des vols est presque définitif environ 100 jours avant ; le personnel au sol de l'été se recrute 3 à 4 mois avant ; le dossier des créneaux FAA de l'été est à rendre en octobre ; les plannings mensuels des pilotes sortent vers le 15 du mois précédent.

Tout ce que voit le manager (fiche, note de l'IA, alertes, mails) sort en **anglais** par défaut ; pour le français, mettre `langue` = `fr`. Les noms des réglages sont donnés en français, avec l'anglais entre parenthèses. Remplacer `<compte>` par ton nom de compte GitHub.

### 1. Une seule fois : les réglages

1. **Le mail d'envoi.** Créer une adresse Gmail réservée au projet (pas ton adresse personnelle). Activer la validation en deux étapes, puis créer un **mot de passe d'application** (compte Google → Sécurité → Mots de passe des applications). Gmail refuse les envois avec le mot de passe normal.
2. **Le plugin Email.** Dify → **Plugins** → Marketplace → « Email » (éditeur langgenius) → Installer. Dans son autorisation : serveur `smtp.gmail.com`, port `587`, chiffrement STARTTLS, identifiant = l'adresse Gmail du projet, mot de passe = le mot de passe d'application. Ces informations restent dans Dify, jamais sur GitHub.
3. **Le modèle.** Dify → Paramètres → **Model Provider** : la clé Gemini (gratuite) ou Claude (payante). Nous utilisons Gemini 3.5 : notre premier prompt était trop vague pour lui, les prompts actuels ont donc été resserrés après ce test.

### 2. Les adresses des données

Les deux requêtes HTTP de chaque workflow utilisent :
- BTS : `https://raw.githubusercontent.com/<compte>/mini-assistant-delta/main/donnees/Airline_Delay_Cause.csv`
- Suivi : `https://raw.githubusercontent.com/<compte>/mini-assistant-delta/main/donnees/suivi_mainline.csv`

Les fichiers font environ 540 Ko et 350 Ko, sous la limite des requêtes HTTP de Dify. Ils sont mis à jour par GitHub le 20 de chaque mois.

### 3. Workflow A : fiche à la demande

On repart du workflow existant (voir le mode d'emploi du zip), avec deux changements.

1. **Début** : garder `aeroport`, `mois` et `langue` (`en` pour l'anglais). Supprimer `fichier_bts` et `fichier_suivi`. `mois` peut valoir 0 : le bilan annuel des 12 mois.
2. Remplacer les deux **Extracteurs de documents** par deux **Requêtes HTTP** (HTTP Request), méthode GET, avec les adresses de la partie 2. Dans **Gestion des erreurs** (Error Handling), laisser « Aucune » : si GitHub ne répond pas, mieux vaut un arrêt qu'une fiche vide.
3. **Code « calcul »** : `bts` = `HTTP BTS / body`, `suivi` = `HTTP suivi / body`. Le reste ne change pas.
4. **Mettre le code à jour** : coller dans les nœuds Code les versions de ce dossier (`noeud_code_calcul.py`, `noeud_code_imprevu.py`, `noeud_code_icao.py`). Dans le **LLM**, message Système : `You write short operational briefings for Delta Air Lines managers. Use only the numbers in DATA. Follow the format and the rules exactly. When something is not in DATA, leave it out.` Déclarer leurs sorties (Output Variables, toutes en String) : OACI = `aeroport`, `icao`, `lat`, `lon` ; imprévu = `imprevu`, `resume`, `alerte` ; calcul = `fiche`, `prompt`. Dans le Code « imprévu », relier l'entrée `mois` (Number) à `Début / mois` : pour un autre mois que le mois en cours, l'IA ne reçoit pas la météo du jour. Une sortie non déclarée donne l'erreur « Not all output parameters are validated ». Signe que l'ancien code est encore là : une note en anglais quand `langue` = `fr`, une partie « SELF-CHECK » quand `langue` = `fr`, des chiffres dans le message aux passagers, la même suggestion écrite deux fois, un pourcentage au bout d'une suggestion d'un « Normal month », ou la phrase « There is no TODAY'S EVENT block ».

### 4. Workflow B : alerte du matin

Créer un nouveau workflow : **Studio** → **Créer depuis zéro** → **Workflow**.

1. Supprimer le nœud Début, puis ajouter un **Déclencheur planifié** (clic droit → Ajouter un nœud → Start → **Schedule Trigger**) : tous les jours à 6 h, ou l'expression `0 6 * * *`. Vérifier le fuseau horaire affiché dans les 5 prochaines exécutions.
2. **Variables d'environnement** (bouton ENV en haut du workflow) :
   - `aeroport` : type String, valeur `MCO` ;
   - `email_manager` : type **Secret**, l'adresse du manager.
3. Les nœuds des imprévus, comme dans le mode d'emploi du zip : **Code « OACI »** (entrée `aeroport` = la variable d'environnement `aeroport`), **Requête HTTP « météo »**, **Requête HTTP « FAA »**, **Requête HTTP « points »**, **Code « lien prévision »**, **Requête HTTP « prévision 7 jours »**. Pour les quatre requêtes : Gestion des erreurs → Valeur par défaut.
4. **Code « imprévu »** : `aeroport`, `taf`, `faa`, `prevision` comme dans le zip. Ne pas relier `langue` : le résumé sort en anglais. **Ne pas** relier `mois` : sans mois, le nœud décrit aujourd'hui et les 7 prochains jours. Sorties (String) `imprevu`, `resume`, `alerte`, `evenements`. `evenements` range les faits pour le mail (voir `docs/ALERTE_DU_MATIN.md`) : sans elle déclarée, Dify affiche « Not all output parameters are validated ».
5. **SI/SINON** (IF/ELSE) : `imprévu / alerte` **est** `oui`.
6. Branche SI : nœud **LLM** « alerte ». Système : `You write short operational alerts for Delta Air Lines managers. Use only the facts given. When something is not given, leave it out.` Utilisateur : le texte ci-dessous ; à la place de `{{imprevu}}`, insérer la variable `imprévu / imprevu` (taper `/`). Vérifier qu'elle apparaît en bleu : sans elle, le modèle invente (aéroport, neige…). Le mail sort en anglais.

   Les deux prévisions météo ne disent pas la même chose, et c'est normal : la **prévision de l'aéroport** (TAF, aviationweather.gov) ne couvre que les 24 à 30 prochaines heures, mais elle est précise ; la **prévision de la zone** (service météo américain, NWS) couvre 7 jours, par périodes de 12 heures, avec une probabilité. Le nœud « imprévu » nomme chaque ligne d'après sa source, écrit « possible » quand le NWS dit « Chance » (30 à 50 %), ajoute « not confirmed » quand la TAF couvre la même période sans rien signaler, et ignore les périodes déjà passées.

   ```
   Write one sentence in English (25 words maximum) for the manager of the Delta Air Lines station named in the BLOCK below:
   the main risk and its day.
   Use only the BLOCK. If the BLOCK says the risk is "possible" or "not confirmed", say it in the sentence.
   No hour, no percentage and no action: the email already lists the time windows and the actions.
   If the BLOCK reports no risk, write only: "No risk reported for today and the next 7 days."
   If the BLOCK is empty, write only: "Data unavailable: no alert."

   BLOCK:
   {{imprevu}}
   ```
   Le LLM n'écrit plus qu'une phrase : le niveau de risque, la liste des créneaux et les actions viennent du code (aucun chiffre ne peut être inventé).
7. **Code « mail »** (Python 3), après le LLM : coller `noeud_code_mail.py`. Entrées (String) : `aeroport` = `OACI / aeroport` ; `ia` = `LLM / text` ; `evenements` = `imprévu / evenements`. (L'ancienne entrée `donnees` = `imprévu / resume` peut être supprimée : avec `evenements`, elle n'est plus utilisée.) Sorties (String) : `html`, `texte`, `apercu`. Pas d'entrée `genre` : sans fiche, le nœud sait que c'est l'alerte. Il habille le mail aux couleurs de la charte Delta (voir partie 7) sans changer le texte.
8. Nœud **Email** (outil du plugin) : destinataire = la variable d'environnement `email_manager` ; objet = `Weather and FAA alert ` suivi de la variable `OACI / aeroport` ; contenu = `mail / html`, **seule**, sans autre texte ni variable (si le mail arrive sans mise en page, c'est que le contenu est encore `LLM / text` ou `imprévu / resume`) ; **Convert to HTML** (Convertir en HTML) = **activé**.
9. Relier la branche SINON directement à un nœud **Fin** : les jours calmes, aucun mail.
10. **Publier** (Publish) : le déclencheur ne tourne qu'une fois le workflow publié. Pour tester sans attendre 6 h : sur le déclencheur, « Exécuter cette étape » (Run this step).

### 5. Workflow C : fiche du 1er

1. **Déclencheur planifié** : mensuel, le 1er à 7 h, ou `0 7 1 * *`.
2. **Variables d'environnement** : `aeroport` (String) et `email_manager` (Secret), comme pour B.
3. **Code « rappel »** (Python 3) : entrée `aeroport` = variable d'environnement `aeroport` ; coller `noeud_code_rappel.py` ; sorties `mois_cible` (Number), `mois_annuel` (Number), `annuel` (String), `objet` (String), `message` (String).
4. **Requête HTTP « BTS »** et **Requête HTTP « suivi »** : les adresses de la partie 2.
5. **Code « calcul »** : coller `noeud_code_calcul.py` (la dernière version du dépôt : chaque nœud Code garde sa propre copie, celle du workflow A ne met pas à jour celle de C) ; entrées `bts` = `HTTP BTS / body`, `suivi` = `HTTP suivi / body`, `aeroport` = variable d'environnement, `mois` = `rappel / mois_cible`. Ne pas relier `langue` : la fiche sort en anglais. Sorties `fiche` et `prompt`.
6. **LLM** : le même message Système que dans le workflow A ; Utilisateur = `calcul / prompt`. Pas de bloc d'imprévus : le mois est dans 3 mois.
7. **Code « mail »** (Python 3) : coller `noeud_code_mail.py`. Entrées (String) : `aeroport` = variable d'environnement ; `intro` = `rappel / message` ; `fiche` = `calcul / fiche` ; `ia` = `LLM / text`. Sorties (String) : `html`, `texte`, `apercu`.
8. **Email** : destinataire `email_manager` ; objet = `rappel / objet` ; contenu = `mail / html` ; **Convert to HTML** = **activé**.
9. **En octobre, le bilan annuel** : après l'Email, un **SI/SINON** sur `rappel / annuel` **est** `oui`. Branche SI : un deuxième **Code « calcul »** (même code ; `mois` = `rappel / mois_annuel`), un deuxième **LLM** (Utilisateur = son `prompt`), un deuxième **Code « mail »** (`aeroport`, `fiche` = la `fiche` du deuxième calcul, `ia` = le texte du deuxième LLM, pas d'`intro`) et un deuxième **Email** (objet `Yearly calendar`, contenu = son `html`, Convert to HTML activé). Les deux branches finissent sur **Fin**.
10. **Publier**.

### 6. Avant la présentation

- Lancer A pour MCO, mois 7 : la fiche doit être identique à celle d'avant (mêmes chiffres).
- Lancer B avec « Exécuter cette étape » sur le déclencheur. Les jours calmes, rien n'arrive : c'est normal. Pour voir un mail, changer provisoirement la condition en `alerte` **n'est pas vide** (is not empty), lancer, puis remettre **est** `oui`.
- Si un champ des en-têtes (Headers) refuse le texte : **Import from cURL** avec `curl -H "User-Agent: mini-assistant-delta (projet etudiant)" "https://api.weather.gov/x"`, puis remettre l'URL avec les variables.
- Lancer C de la même façon : un mail avec la fiche du mois dans 3 mois.
- Vérifier chaque note de l'IA avec `verifier_reponse_IA.md`.

### 7. La mise en page des mails (charte Delta)

Le nœud « mail » ne change aucun mot : il reprend la fiche, la note de l'IA, l'alerte et les données en direct, et les met en forme.

- **Charte** : bandeau Delta Blue (`#003366`) avec le logo blanc en haut à gauche (fond foncé, donc logo inversé, avec la marge demandée), filet Delta Red (`#C01933`), texte blanc sur les fonds de couleur, couleurs tertiaires en petites touches seulement (niveau du mois).
- **En tête** : ce qu'il faut retenir. Fiche : le niveau (Normal month, At-risk, Recurring…), le taux de la dernière année et la prochaine étape. Alerte : le niveau de risque en couleur (High / Medium / Low), le statut FAA en direct, une seule liste de créneaux (heure locale et UTC, source sur chaque ligne) et les actions à cocher, liées aux créneaux (voir `docs/ALERTE_DU_MATIN.md`).
- **Fiche** : les taux par année en barres (rouge au-dessus du seuil de 25 %), les causes en tableau (écart en rouge s'il monte, en vert s'il baisse), le message aux passagers en citation, la note de l'IA dans un encadré orange « à vérifier ».
- **Boîtes mail** : tableaux et styles en ligne, largeur 600 px, lisible sur téléphone  ; conçu pour Gmail, Outlook et Apple Mail. Le logo est une image du dépôt (`dify/mail/delta_logo_white.png`) : si la boîte bloque les images, le mot DELTA s'affiche à la place.
- **Version texte** : la sortie `texte` est le même mail sans mise en page (lisible dans le journal de Dify). Le plugin Email met dans la partie texte du mail le contenu tel quel, ici le code HTML : seules les rares boîtes « texte seul » le verraient. Pour un mail en texte simple, mettre `mail / texte` comme contenu et désactiver Convert to HTML.
- **Pied de page** : il précise que c'est un projet étudiant, pas une communication officielle de Delta Air Lines.

### 8. Le master workflow « Delta Flight IQ »

Un Chatflow où le manager pose sa question (« Brief me on MCO for July », « Any FAA risk at ATL today? ») et qui appelle A ou une copie de B sans mail. Mise en place : `docs/MASTER_WORKFLOW.md`.

### Ce qui reste privé

L'adresse du manager, le mot de passe d'application Gmail et la clé du modèle restent dans Dify (variable Secret, autorisation du plugin, Model Provider). Ne pas exporter le workflow (DSL) dans le dépôt GitHub (le modèle du master, `dify/master/delta_flight_iq_master.yml`, est écrit par un script, pas exporté).
