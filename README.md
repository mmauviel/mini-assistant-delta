# Delta mini-assistant: automatic data / Mini-assistant Delta : données automatiques

**[English](#english) · [Français](#français)**

<a id="english"></a>
## English

Student project (AIB, Part 3): a mini-assistant that helps the manager of a Delta airport prepare for difficult months. The code calculates, the AI writes, a human validates. The mini-assistant runs in Dify; this repository supplies its data and updates it automatically every month.

### Videos

| Video | Length | Link |
| --- | --- | --- |
| Promo: Delta Flight IQ in 60 s | 60 s | [youtu.be/fDjwkgcLGic](https://youtu.be/fDjwkgcLGic) |
| Technical video: how it works | 3 min | [youtu.be/5VNDbifSOKQ](https://youtu.be/5VNDbifSOKQ) |
| Chat demo (Delta Flight IQ Chat) | 59 s | [youtu.be/bSyYLSGmy2E](https://youtu.be/bSyYLSGmy2E) |
| Morning alert | 26 s | [youtu.be/1Hcik2UQA_Y](https://youtu.be/1Hcik2UQA_Y) |
| Monthly briefing | 51 s | [youtu.be/OlXEZBOE914](https://youtu.be/OlXEZBOE914) |

Example e-mails: [Morning alert](docs/ALERTE_DU_MATIN_apercu.png) · [Monthly briefing (July)](docs/MAIL_fiche_du_1er_MCO_juillet.png) · [Yearly calendar](docs/MAIL_calendrier_annuel_MCO.png)

### What the repository does

- **On the 20th of each month**, GitHub Actions runs `src/mise_a_jour.py`:
  1. downloads BTS flights up to the latest published month (the BTS publishes about 2 months after the month concerned);
  2. rebuilds the delay-cause file from these flights;
  3. downloads hourly weather for the 161 airports (METAR archives of Iowa State University);
  4. follows each delayed aircraft back to the flight that started the delay and adds the weather;
  5. publishes the two files that Dify reads in `donnees/`.
- **Dify reads these files at their "raw" address**, for example:
  `https://raw.githubusercontent.com/<account>/mini-assistant-delta/main/donnees/Airline_Delay_Cause.csv`

All data is public and free. The repository can be public: it contains no secrets.

### Contents

| Folder | Contents |
| --- | --- |
| `donnees/` | The two files read by Dify (`Airline_Delay_Cause.csv`, `suivi_mainline.csv`) and the update date |
| `src/` | The data pipeline (downloads, aircraft tracking, weather, files for Dify) |
| `tests/` | The tests: `python -m pytest -q tests` |
| `dify/` | The code of the Dify nodes and the guide to the automatic workflows (morning alert, monthly briefing, October yearly review), with the mail layout in Delta colours |
| `dify/master/` | The "Delta Flight IQ" master workflow: a Chatflow that calls A or B depending on the question (guide: `docs/MASTER_WORKFLOW.md`) |
| `docs/` | The documentation (master workflow) |
| `.github/workflows/` | The monthly update and the tests |

### Getting started

1. Create an empty **public** repository on GitHub and put this whole folder in it ("Add file" → "Upload files" button, or `git push`).
2. **Actions** tab: allow workflows if GitHub asks.
3. **Settings** → **Actions** → **General** → **Workflow permissions**: tick "Read and write permissions", so that the update can save `donnees/`.
4. To test right away: **Actions** → "Mise à jour des données" (data update) → **Run workflow**. The first run is the longest (45 months of flights, weather for 161 airports).
5. In Dify, follow `dify/GUIDE_DIFY.md`.

### What never goes on GitHub

A public repository can be read by anyone, and GitHub keeps the history: a deleted file stays visible in older versions. Never put there:

| Information | Where to keep it instead |
| --- | --- |
| Gmail password or app password | Dify → Plugins → Email → authorisation |
| Model API key (Gemini, Claude…) | Dify → Settings → Model Provider |
| Dify API key | Nowhere in the repository (this project does not need one) |
| Manager's e-mail address | Dify → environment variable of type **Secret** |
| Dify workflow export (`.yml` / DSL file) | On your computer: it may contain private settings. Only exception: `dify/master/delta_flight_iq_master.yml`, written by a script, with no private settings (a test checks this) |

**Before each push to GitHub:**
- check the list of files being sent: only `README`, `src/`, `tests/`, `dify/`, `docs/`, `donnees/`, `.github/`, `requirements.txt`, `.gitignore`;
- search for the words `password`, `key`, `token`, `@gmail` in what you add;
- keep GitHub's protection turned on (Settings → Code security → Secret scanning and Push protection): it blocks most keys from being pushed.

**If a secret is pushed by mistake:** change it immediately (new app password, new key). Deleting the file is not enough, because of the history.

The update workflow uses no secret: the `GITHUB_TOKEN` is provided by GitHub, limited to this repository, and is only used to save `donnees/`.

### Limits

- Delay causes are reported by the airlines; a delay with several causes is split in proportion to the minutes.
- The BTS only covers US domestic flights.
- The update depends on the BTS and Iowa State University websites being available. If either does not respond, the workflow fails without publishing anything, and GitHub sends an e-mail to the repository owner.
- If a PR is merged during the update (about 2 h), the workflow first pulls in those changes before publishing. Flights already downloaded are kept even if the run fails, so a rerun is faster.
- GitHub pauses scheduled jobs of a public repository with no activity for 60 days; the monthly update should prevent this. Otherwise, restart them from the Actions tab.

---

<a id="français"></a>
## Français

Projet étudiant (AIB, Partie 3) : un mini-assistant qui aide le responsable d'un aéroport Delta à préparer les mois difficiles. Le code calcule, l'IA rédige, un humain valide. Le mini-assistant tourne dans Dify ; ce dépôt lui fournit les données et les met à jour tout seul chaque mois.

### Vidéos

| Vidéo | Durée | Lien |
| --- | --- | --- |
| Promo : Delta Flight IQ en 60 s | 60 s | [youtu.be/fDjwkgcLGic](https://youtu.be/fDjwkgcLGic) |
| Vidéo technique : comment ça marche | 3 min | [youtu.be/5VNDbifSOKQ](https://youtu.be/5VNDbifSOKQ) |
| Démo du chat (Delta Flight IQ Chat) | 59 s | [youtu.be/bSyYLSGmy2E](https://youtu.be/bSyYLSGmy2E) |
| Alerte du matin | 26 s | [youtu.be/1Hcik2UQA_Y](https://youtu.be/1Hcik2UQA_Y) |
| Fiche du 1er | 51 s | [youtu.be/OlXEZBOE914](https://youtu.be/OlXEZBOE914) |

Exemples de mails : [Alerte du matin](docs/ALERTE_DU_MATIN_apercu.png) · [Fiche du 1er (juillet)](docs/MAIL_fiche_du_1er_MCO_juillet.png) · [Calendrier annuel](docs/MAIL_calendrier_annuel_MCO.png)

### Ce que fait le dépôt

- **Le 20 de chaque mois**, GitHub Actions lance `src/mise_a_jour.py` :
  1. télécharge les vols du BTS jusqu'au dernier mois publié (le BTS publie environ 2 mois après le mois concerné) ;
  2. refait le fichier des causes de retard à partir de ces vols ;
  3. télécharge la météo heure par heure des 161 aéroports (archives METAR de l'université de l'Iowa) ;
  4. suit chaque avion en retard jusqu'au vol qui a lancé le retard et ajoute la météo ;
  5. publie les deux fichiers que lit Dify dans `donnees/`.
- **Dify lit ces fichiers à leur adresse « raw »**, par exemple :
  `https://raw.githubusercontent.com/<compte>/mini-assistant-delta/main/donnees/Airline_Delay_Cause.csv`

Toutes les données sont publiques et gratuites. Le dépôt peut être public : il ne contient aucun secret.

### Contenu

| Dossier | Contenu |
| --- | --- |
| `donnees/` | Les deux fichiers lus par Dify (`Airline_Delay_Cause.csv`, `suivi_mainline.csv`) et la date de mise à jour |
| `src/` | La chaîne de données (téléchargements, suivi des avions, météo, fichiers pour Dify) |
| `tests/` | Les tests : `python -m pytest -q tests` |
| `dify/` | Le code des nœuds Dify et le guide des workflows automatiques (alerte du matin, fiche du 1er, bilan d'octobre), avec la mise en page des mails aux couleurs de Delta |
| `dify/master/` | Le master workflow « Delta Flight IQ » : un Chatflow qui appelle A ou B selon la question (guide : `docs/MASTER_WORKFLOW.md`) |
| `docs/` | La documentation (master workflow) |
| `.github/workflows/` | La mise à jour mensuelle et les tests |

### Mise en route

1. Créer un dépôt **public** vide sur GitHub et y déposer tout ce dossier (bouton « Add file » → « Upload files », ou `git push`).
2. Onglet **Actions** : autoriser les workflows si GitHub le demande.
3. Onglet **Settings** → **Actions** → **General** → **Workflow permissions** : cocher « Read and write permissions », pour que la mise à jour puisse enregistrer `donnees/`.
4. Pour tester tout de suite : **Actions** → « Mise à jour des données » → **Run workflow**. Le premier lancement est le plus long (45 mois de vols, 161 aéroports de météo).
5. Dans Dify, suivre `dify/GUIDE_DIFY.md`.

### Ce qui ne va jamais sur GitHub

Un dépôt public est lisible par tout le monde, et GitHub garde l'historique : un fichier supprimé reste visible dans les anciennes versions. Ne jamais y mettre :

| Information | Où la ranger à la place |
| --- | --- |
| Mot de passe Gmail ou mot de passe d'application | Dify → Plugins → Email → autorisation |
| Clé API du modèle (Gemini, Claude…) | Dify → Paramètres → Model Provider |
| Clé API de Dify | Nulle part dans le dépôt (ce projet n'en a pas besoin) |
| Adresse mail du manager | Dify → variable d'environnement de type **Secret** |
| Export du workflow Dify (fichier `.yml` / DSL) | Sur ton ordinateur : il peut contenir des réglages privés. Seule exception : `dify/master/delta_flight_iq_master.yml`, écrit par un script, sans aucun réglage privé (un test le vérifie) |

**Avant chaque envoi sur GitHub :**
- relire la liste des fichiers envoyés : seulement `README`, `src/`, `tests/`, `dify/`, `docs/`, `donnees/`, `.github/`, `requirements.txt`, `.gitignore` ;
- chercher les mots `password`, `key`, `token`, `@gmail` dans ce que tu ajoutes ;
- laisser activée la protection de GitHub (Settings → Code security → Secret scanning et Push protection) : elle bloque l'envoi de la plupart des clés.

**Si un secret part par erreur :** le changer tout de suite (nouveau mot de passe d'application, nouvelle clé). Supprimer le fichier ne suffit pas, à cause de l'historique.

Le workflow de mise à jour n'utilise aucun secret : le jeton `GITHUB_TOKEN` est fourni par GitHub, limité à ce dépôt, et ne sert qu'à enregistrer `donnees/`.

### Limites

- Les causes de retard sont déclarées par les compagnies ; un retard à plusieurs causes est réparti au prorata des minutes.
- Le BTS ne couvre que les vols intérieurs américains.
- La mise à jour dépend de la disponibilité des sites du BTS et de l'université de l'Iowa. Si l'un d'eux ne répond pas, le workflow échoue sans rien publier, et GitHub envoie un mail au propriétaire du dépôt.
- Si une PR est fusionnée pendant la mise à jour (environ 2 h), le workflow reprend d'abord ses changements avant de publier. Les vols déjà téléchargés sont gardés même en cas d'échec, donc une relance est plus rapide.
- GitHub met en pause les tâches planifiées d'un dépôt public resté 60 jours sans activité ; la mise à jour mensuelle devrait l'éviter. Sinon, les relancer depuis l'onglet Actions.
