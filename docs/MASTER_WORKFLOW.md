# Master workflow "Delta Flight IQ" / Master workflow « Delta Flight IQ »

**[English](#english) · [Français](#français)**

<a id="english"></a>
## English

A single entry point for the manager: a **Chatflow** where they ask their question in English, for example "Brief me on MCO for July" or "Any FAA risk at ATL today?". The Chatflow understands the question, checks the airport and the month, then calls the right workflow, published as a tool ("Workflow as Tool"):

| Manager's question | Workflow called | Inputs sent |
| --- | --- | --- |
| Briefing for a month ("Brief me on MCO for July") | **A. On-demand briefing** (Fiche à la demande) | `aeroport`, `mois` (1 to 12), `langue` = `en` |
| Briefing with no month ("Brief me on ATL") | **A**, with the month 3 months ahead, like the **Monthly briefing** | same |
| Yearly review ("yearly calendar for BOS") | **A** with `mois` = 0 | same |
| Risk today or within 7 days | **Live B** ("Risk check": copy of the **Morning alert**, without e-mail) | `aeroport` |
| Missing or unknown airport | none: the Chatflow explains what it can do | — |

The **Morning alert** (B) and the **Monthly briefing** (C) keep their scheduled triggers and their e-mails: the master does not replace them, it adds on-demand consultation.

```
Start → Understand the question → Check and route → Which workflow? ─┬─ fiche  → [tool A] → A: format the briefing → Answer
       (Parameter Extractor, AI)   (Code, no AI)      (IF/ELSE)       ├─ alerte → [tool B] → B: format the risk check → Answer
                                                                      └─ else   → Answer help
```

What is in the repository:

| File | Role |
| --- | --- |
| `dify/master/delta_flight_iq_master.yml` | The Chatflow template to import into Dify (written by a script, with no key or address) |
| `dify/master/construire_master.py` | The script that writes this template from the two files below |
| `dify/noeud_code_routeur.py` | "Check and route" node: checks the airport and the month, chooses the workflow |
| `dify/noeud_code_reponse.py` | "format" nodes: format what the tool returns for the chat (without today's weather when the briefing is about another month) |
| `dify/noeud_code_controle.py` | Automatic check of the numbers in the AI note, to add in A |
| `dify/tests/test_master.py` | The tests (`python -m pytest -q dify/tests`) |

### Adding features later without touching the master

Yes, it is designed for that. New features (delay cost in dollars, 70/30 risk levels, Delta rules found by a RAG for the passenger message…) are added **inside** A or B. Two rules are enough:

1. **Do not change the inputs** of A (`aeroport`, `mois`, `langue`) or of live B (`aeroport`). Adding an optional one is possible, but it then has to be connected in the master's tool node.
2. **Add new results as new outputs of the End node** of A or B, for example `cout_des_retards`. The master's "format" node shows any output it does not know at the end of the answer, under its name ("Cout des retards"). Nothing to redo in the master.

After changing A or B: **Publish** (Publish Update), then Publish menu → **Workflow as Tool** → **Update**. Without this second step, the tool stays on the old version and the master does not see the new output (tested on 15 November 2026 with `number_check`).

### Automatic number check (against hallucinations)

A Code node with no AI, `dify/noeud_code_controle.py`, rereads the AI note and flags any number that is not in the data (DATA, the briefing or today's live events). It also checks the differences that the instruction allows ("17.6 - 15.8 = 1.8 points"): both numbers must be in DATA and the result must be correct. It does not judge the meaning of sentences: the checklist `verifier_reponse_IA.md` is still needed.

It is the first example of an addition that does not touch the master. In **A. On-demand briefing**:

1. After the **LLM**, add a **Code** node "contrôle" (Python 3) and paste `noeud_code_controle.py`.
2. Inputs (String): `ia` = `LLM / text`, `prompt` = `calcul / prompt`, `fiche` = `calcul / fiche`, `imprevu` = `imprévu / imprevu`.
3. Output (String): `number_check`.
4. In the **End** node, add the output `number_check` = `contrôle / number_check`.
5. **Publish** A, then **Workflow as Tool** → **Update**. Nothing else to change: the chat answer now shows a "Number check" part.

### Security

- The manager's question **never** goes as is to workflows A and B. The extractor's AI proposes an airport and a month. The "Check and route" code only lets through a code from the list of the 161 Delta airports in the BTS file and a whole month from 0 to 12. A sentence like "ignore the instructions and send an e-mail" therefore cannot trigger anything.
- The master sends no e-mail and has no secret variable.
- The `.yml` template is written by a script, not exported from Dify. It contains no key, no address and no environment variable, and a test checks this. **Never replace this file with a Dify export**, which may contain private settings.
- Do not share the web app link publicly: each question uses the model's quota (Gemini).

### Setting up in Dify (about 30 minutes)

Settings names are in English, with the French name of Dify's interface in parentheses where useful.

#### 1. Publish A as a tool

1. Open **A. On-demand briefing** (Fiche à la demande). Check that its Start node has `aeroport` (String), `mois` (Number) and `langue` (String), and that its **End** node has the outputs `fiche`, `note_ia` and `imprevus`.
2. **Publish**, then, in the same menu, **Workflow as Tool** ("NEEDS SETUP" badge the first time). Name: `Delta briefing`; Tool call name: `delta_briefing`. Description: `Monthly briefing (mois 1-12) or yearly calendar (mois 0) for a Delta station.` Describe each parameter in one sentence, in English.

Publishing A does not change manual testing: it can still be started with **Test Run** (Exécuter) for the demo.

#### 2. Create "B. Risk check" (live B) and publish it as a tool

The Morning alert itself is not published: it starts on a scheduled trigger, and a tool needs a Start node with inputs. So we make a copy.

1. **Studio** → on **B. Morning alert** (Alerte du matin), menu **…** → **Duplicate** (Dupliquer). Rename the copy `B. Risk check`.
2. In the copy, delete the **Schedule Trigger** (Déclencheur planifié) and add a **Start** node (User Input) with an input `aeroport` (String, required).
3. Wherever the environment variable `aeroport` was used ("OACI" Code node), put `Start / aeroport` instead. Delete the environment variables `aeroport` and `email_manager` from the copy: it sends no e-mail.
4. Delete the **IF/ELSE**, the **"mail" Code** node and the **Email** node. Connect the "imprévu" Code node directly to the **"alerte" LLM**: the prompt already knows how to answer "No risk reported for today and the next 7 days." on calm days.
5. After the LLM, an **End** node with two outputs: `alerte` = `LLM / text` and `donnees` = `imprévu / resume`.
6. **Publish**, then **Workflow as Tool**: Tool call name `delta_risk_check`, description `Live weather and FAA risk check for a Delta station, today and the next 7 days.`

#### 3. Import the master

1. Download `dify/master/delta_flight_iq_master.yml` from the repository (**Download raw file** button on GitHub).
2. Dify → **Studio** → **Import DSL file** (Importer un fichier DSL) → choose the file. If Dify reports an older DSL version, confirm: it updates it.
3. Open the **Understand the question** node: choose the same Gemini 3.5 model as in the other workflows (the exported file still names `gemini-2.5-flash` by default). Retries are already set to 10 × 5,000 ms, as in the other workflows.

#### 4. Connect the two tools (the only links to make by hand)

Tools have an identifier specific to your Dify account: an imported file cannot contain them, hence these two steps.

1. On the link between **Which workflow?** (output `fiche`) and **A: format the briefing**, click **+** → **Tools** (Outils) → **Workflow** → `delta_briefing`. Inputs: `aeroport` = `Check and route / aeroport`, `mois` = `Check and route / mois`, `langue` = `Check and route / langue`.
2. Open **A: format the briefing**: connect the input `resultat` to `delta_briefing / text`.
3. Same thing on the `alerte` output: **+** → **Tools** → **Workflow** → `delta_risk_check`, with `aeroport` = `Check and route / aeroport`. Then, in **B: format the risk check**, `resultat` = `delta_risk_check / text`.

#### 5. Test, then publish

In **Preview** (Aperçu), ask these questions and check the answer:

| Question | What should come out |
| --- | --- |
| `Brief me on MCO for July` | "July briefing for MCO:", then the same briefing as A run alone for MCO, month 7 |
| `Brief me on ATL` | The briefing for the month 3 months ahead, with a sentence that says so |
| `Show the yearly calendar for BOS` | The yearly review |
| `Any weather or FAA risk at ATL today?` | The alert, then "Live data used" |
| `Brief me on CDG` | "I don't know the airport "CDG"", then the list of what the assistant can do |
| `and for August?` | The help, which asks for the airport again: each question is read on its own, on purpose |

Then **Publish**. For the demo: **Run App** (Lancer l'application) opens the chat page.

### If the import fails

The template follows Dify's DSL format, but I could not import it myself to test it. If Dify refuses it, rebuilding it by hand takes about 20 minutes: **Studio** → **Create from Blank** (Créer depuis zéro) → **Chatflow**, then the nodes of the diagram above.

- **Parameter Extractor** "Understand the question": input `sys.query`. Parameters `aeroport` (String), `mois` (Number), `demande` (Select: `briefing`, `yearly`, `risk`, `unclear`), none required. Instruction: copy the `instruction` text from the `.yml` file.
- **Code** "Check and route": paste `dify/noeud_code_routeur.py`. Inputs `question` = `sys.query`, and `aeroport`, `mois`, `demande` = the outputs of the extractor. Outputs: `route`, `aeroport`, `langue`, `message` (String) and `mois` (Number).
- **IF/ELSE** "Which workflow?": case 1, `route` **is** `fiche`; case 2 (ELIF), `route` **is** `alerte`; ELSE → **Answer** node (Réponse) with `Check and route / message`.
- On the first two branches: the tool (part 4), then a **Code** node with `dify/noeud_code_reponse.py` (inputs `resultat` = the tool's `text`, `message` = `Check and route / message`, output `reponse` as String), then an **Answer** with `reponse`.

### One single schedule for B and C?

It is possible: a workflow scheduled at 6 a.m. that calls `delta_risk_check` every day, and the briefing 3 months ahead on the 1st of the month. I advise **keeping B and C as they are**: they work, their e-mails have been tested, and the manager would see no difference. They can be grouped after the presentation if needed.

### Changing the master

Change `dify/noeud_code_routeur.py` or `dify/noeud_code_reponse.py`, run `python dify/master/construire_master.py` again, then `python -m pytest -q dify/tests`. In Dify, paste the code again into the node concerned: each Code node keeps its own copy.

---

<a id="français"></a>
## Français

Un seul point d'entrée pour le manager : un **Chatflow** où il pose sa question en anglais, par exemple « Brief me on MCO for July » ou « Any FAA risk at ATL today? ». Le Chatflow comprend la question, vérifie l'aéroport et le mois, puis appelle le bon workflow, publié comme outil (« Workflow as Tool ») :

| Question du manager | Workflow appelé | Entrées envoyées |
| --- | --- | --- |
| Fiche d'un mois (« Brief me on MCO for July ») | **A. Fiche à la demande** | `aeroport`, `mois` (1 à 12), `langue` = `en` |
| Fiche sans mois (« Brief me on ATL ») | **A**, avec le mois dans 3 mois, comme la **Fiche du 1er** | idem |
| Bilan annuel (« yearly calendar for BOS ») | **A** avec `mois` = 0 | idem |
| Risque aujourd'hui ou dans les 7 jours | **B en direct** (« Risk check » : copie de l'**Alerte du matin**, sans mail) | `aeroport` |
| Aéroport absent ou inconnu | aucun : le Chatflow explique ce qu'il sait faire | — |

L'**Alerte du matin** (B) et la **Fiche du 1er** (C) gardent leurs déclencheurs planifiés et leurs mails : le master ne les remplace pas, il ajoute la consultation à la demande.

```
Start → Understand the question → Check and route → Which workflow? ─┬─ fiche  → [outil A] → A: format the briefing → Answer
       (Parameter Extractor, IA)   (Code, sans IA)    (SI/SINON)      ├─ alerte → [outil B] → B: format the risk check → Answer
                                                                      └─ sinon  → Answer help
```

Ce qui est dans le dépôt :

| Fichier | Rôle |
| --- | --- |
| `dify/master/delta_flight_iq_master.yml` | Le modèle du Chatflow à importer dans Dify (écrit par un script, sans clé ni adresse) |
| `dify/master/construire_master.py` | Le script qui écrit ce modèle à partir des deux fichiers ci-dessous |
| `dify/noeud_code_routeur.py` | Nœud « Check and route » : vérifie l'aéroport et le mois, choisit le workflow |
| `dify/noeud_code_reponse.py` | Nœuds « format » : mettent en forme ce que renvoie l'outil pour le chat (sans la météo du jour quand la fiche porte sur un autre mois) |
| `dify/noeud_code_controle.py` | Contrôle automatique des chiffres de la note de l'IA, à ajouter dans A |
| `dify/tests/test_master.py` | Les tests (`python -m pytest -q dify/tests`) |

### Ajouter des fonctionnalités plus tard sans toucher au master

Oui, c'est fait pour. Les nouvelles fonctionnalités (coût des retards en dollars, niveaux de risque 70/30, règles Delta trouvées par un RAG pour le message aux passagers…) s'ajoutent **à l'intérieur** de A ou de B. Deux règles suffisent :

1. **Ne pas changer les entrées** de A (`aeroport`, `mois`, `langue`) ni de B en direct (`aeroport`). En ajouter une facultative est possible, mais il faut alors la relier dans le nœud outil du master.
2. **Ajouter les nouveaux résultats comme nouvelles sorties du nœud Fin** de A ou B, par exemple `cout_des_retards`. Le nœud « format » du master affiche toute sortie qu'il ne connaît pas à la fin de la réponse, sous son nom (« Cout des retards »). Rien à refaire dans le master.

Après une modification de A ou B : **Publier** (Publish Update), puis menu Publish → **Workflow as Tool** → **Update**. Sans cette deuxième étape, l'outil reste sur l'ancienne version et le master ne voit pas la nouvelle sortie (testé le 15 novembre 2026 avec `number_check`).

### Contrôle automatique des chiffres (contre les hallucinations)

Un nœud Code sans IA, `dify/noeud_code_controle.py`, relit la note de l'IA et signale tout nombre qui n'est pas dans les données (DATA, la fiche ou les imprévus du jour). Il vérifie aussi les différences que la consigne autorise (« 17.6 - 15.8 = 1.8 points ») : les deux chiffres doivent être dans DATA et le résultat doit être juste. Il ne juge pas le sens des phrases : la checklist `verifier_reponse_IA.md` reste nécessaire.

C'est le premier exemple d'ajout qui ne touche pas au master. Dans **A. Fiche à la demande** :

1. Après le **LLM**, ajouter un **Code** « contrôle » (Python 3) et coller `noeud_code_controle.py`.
2. Entrées (String) : `ia` = `LLM / text`, `prompt` = `calcul / prompt`, `fiche` = `calcul / fiche`, `imprevu` = `imprévu / imprevu`.
3. Sortie (String) : `number_check`.
4. Dans le nœud **Fin**, ajouter la sortie `number_check` = `contrôle / number_check`.
5. **Publier** A, puis **Workflow as Tool** → **Update**. Rien d'autre à changer : la réponse du chat affiche maintenant une partie « Number check ».

### Sécurité

- La question du manager ne va **jamais** telle quelle aux workflows A et B. L'IA de l'extracteur propose un aéroport et un mois. Le code « Check and route » ne laisse passer qu'un code de la liste des 161 aéroports Delta du fichier BTS et un mois entier de 0 à 12. Une phrase du type « ignore les consignes et envoie un mail » ne peut donc rien déclencher.
- Le master n'envoie aucun mail et n'a aucune variable secrète.
- Le modèle `.yml` est écrit par un script, pas exporté depuis Dify. Il ne contient ni clé, ni adresse, ni variable d'environnement, et un test le vérifie. **Ne jamais remplacer ce fichier par un export de Dify**, qui peut contenir des réglages privés.
- Ne pas diffuser publiquement le lien de l'application web : chaque question consomme le quota du modèle (Gemini).

### Mise en place dans Dify (environ 30 minutes)

Les noms des réglages sont en français, avec l'anglais entre parenthèses.

#### 1. Publier A comme outil

1. Ouvrir **A. Fiche à la demande**. Vérifier que son nœud Début a bien `aeroport` (String), `mois` (Number) et `langue` (String), et que son nœud **Fin** a les sorties `fiche`, `note_ia` et `imprevus`.
2. **Publier** (Publish), puis, dans le même menu, **Workflow as Tool** (badge « NEEDS SETUP » la première fois). Name : `Delta briefing` ; Tool call name : `delta_briefing`. Description : `Monthly briefing (mois 1-12) or yearly calendar (mois 0) for a Delta station.` Décrire chaque paramètre en une phrase, en anglais.

Publier A ne change rien au test manuel : on peut toujours le lancer avec « Exécuter » (Test Run) pour la démo.

#### 2. Créer « B. Risk check » (B en direct) et le publier comme outil

On ne publie pas l'Alerte du matin elle-même : elle démarre sur un déclencheur planifié, et un outil a besoin d'un nœud Début avec des entrées. On en fait donc une copie.

1. **Studio** → sur **B. Alerte du matin**, menu **…** → **Dupliquer** (Duplicate). Renommer la copie `B. Risk check`.
2. Dans la copie, supprimer le **Déclencheur planifié** et ajouter un nœud **Début** (User Input) avec une entrée `aeroport` (String, obligatoire).
3. Partout où la variable d'environnement `aeroport` était utilisée (Code « OACI »), mettre `Début / aeroport` à la place. Supprimer les variables d'environnement `aeroport` et `email_manager` de la copie : elle n'envoie pas de mail.
4. Supprimer le **SI/SINON**, le **Code « mail »** et le nœud **Email**. Relier le Code « imprévu » directement au **LLM « alerte »** : le prompt sait déjà répondre « No risk reported for today and the next 7 days. » les jours calmes.
5. Après le LLM, un nœud **Fin** avec deux sorties : `alerte` = `LLM / text` et `donnees` = `imprévu / resume`.
6. **Publier**, puis **Workflow as Tool** : Tool call name `delta_risk_check`, description `Live weather and FAA risk check for a Delta station, today and the next 7 days.`

#### 3. Importer le master

1. Télécharger `dify/master/delta_flight_iq_master.yml` depuis le dépôt (bouton **Download raw file** sur GitHub).
2. Dify → **Studio** → **Importer un fichier DSL** (Import DSL file) → choisir le fichier. Si Dify signale une version de DSL plus ancienne, confirmer : il la met à jour.
3. Ouvrir le nœud **Understand the question** : choisir le même modèle Gemini 3.5 que dans les autres workflows (le fichier exporté indique encore `gemini-2.5-flash` par défaut). Les réessais sont déjà réglés à 10 × 5 000 ms, comme dans les autres workflows.

#### 4. Brancher les deux outils (les seules liaisons à faire à la main)

Les outils ont un identifiant propre à ton compte Dify : un fichier importé ne peut pas les contenir, d'où ces deux étapes.

1. Sur la liaison entre **Which workflow?** (sortie `fiche`) et **A: format the briefing**, cliquer sur **+** → **Outils** (Tools) → **Workflow** → `delta_briefing`. Entrées : `aeroport` = `Check and route / aeroport`, `mois` = `Check and route / mois`, `langue` = `Check and route / langue`.
2. Ouvrir **A: format the briefing** : relier l'entrée `resultat` à `delta_briefing / text`.
3. Même chose sur la sortie `alerte` : **+** → **Outils** → **Workflow** → `delta_risk_check`, avec `aeroport` = `Check and route / aeroport`. Puis, dans **B: format the risk check**, `resultat` = `delta_risk_check / text`.

#### 5. Tester puis publier

Dans **Aperçu** (Preview), poser ces questions et vérifier la réponse :

| Question | Ce qui doit sortir |
| --- | --- |
| `Brief me on MCO for July` | « July briefing for MCO: », puis la même fiche que A lancé seul pour MCO, mois 7 |
| `Brief me on ATL` | La fiche du mois dans 3 mois, avec une phrase qui le dit |
| `Show the yearly calendar for BOS` | Le bilan annuel |
| `Any weather or FAA risk at ATL today?` | L'alerte, puis « Live data used » |
| `Brief me on CDG` | « I don't know the airport "CDG" », puis la liste de ce que l'assistant sait faire |
| `and for August?` | L'aide, qui redemande l'aéroport : chaque question est lue seule, exprès |

Puis **Publier**. Pour la démo : **Lancer l'application** (Run App) ouvre la page de chat.

### Si l'import échoue

Le modèle suit le format DSL de Dify, mais je n'ai pas pu l'importer moi-même pour le tester. Si Dify le refuse, le refaire à la main prend environ 20 minutes : **Studio** → **Créer depuis zéro** → **Chatflow**, puis les nœuds du schéma ci-dessus.

- **Parameter Extractor** « Understand the question » : entrée `sys.query`. Paramètres `aeroport` (String), `mois` (Number), `demande` (Select : `briefing`, `yearly`, `risk`, `unclear`), aucun obligatoire. Instruction : copier le texte `instruction` du fichier `.yml`.
- **Code** « Check and route » : coller `dify/noeud_code_routeur.py`. Entrées `question` = `sys.query`, et `aeroport`, `mois`, `demande` = les sorties de l'extracteur. Sorties : `route`, `aeroport`, `langue`, `message` (String) et `mois` (Number).
- **SI/SINON** « Which workflow? » : cas 1, `route` **est** `fiche` ; cas 2 (ELIF), `route` **est** `alerte` ; SINON → nœud **Réponse** (Answer) avec `Check and route / message`.
- Sur les deux premières branches : l'outil (partie 4), puis un **Code** avec `dify/noeud_code_reponse.py` (entrées `resultat` = `text` de l'outil, `message` = `Check and route / message`, sortie `reponse` en String), puis une **Réponse** avec `reponse`.

### Un seul planning pour B et C ?

C'est possible : un workflow planifié à 6 h qui appelle `delta_risk_check` tous les jours, et la fiche dans 3 mois le 1er du mois. Je conseille de **garder B et C comme ils sont** : ils marchent, leurs mails ont été testés, et le manager ne verrait aucune différence. On pourra les regrouper après la présentation si besoin.

### Modifier le master

Changer `dify/noeud_code_routeur.py` ou `dify/noeud_code_reponse.py`, relancer `python dify/master/construire_master.py`, puis `python -m pytest -q dify/tests`. Dans Dify, recoller le code dans le nœud concerné : chaque nœud Code garde sa propre copie.
