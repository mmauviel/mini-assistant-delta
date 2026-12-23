# "Code" node of the "Delta Flight IQ" master workflow: formats, for the chat, what a tool returns
# (workflow A or B published as a tool, "Workflow as Tool").
#
# Why a separate node: a workflow published as a tool returns all its outputs (End node) in one block, as JSON
# in the tool's `text` output. This node puts them back in order and in Markdown. Any output ADDED later
# in A or B (delay cost in dollars, 70/30 risk level, Delta rules found by the RAG…) shows up
# on its own at the end, under its name: the master does not have to change.
#
# Inputs: resultat (the tool's `text` output), message (`message` output of the "routeur" node).
# Output: reponse (Markdown text in English, shown by the Answer node).
import json
import re

# Known outputs, in display order, with their heading. The others follow, titled after their name.
CONNUES = [
    ("fiche", ""),                     # A: the briefing (it already has its own title)
    ("alerte", ""),                    # live B: the AI text (it already starts with "Alert MCO:")
    ("note_ia", "AI note (to check before acting)"),
    ("imprevus", "Live data used"),    # A: what today's APIs say
    ("donnees", "Live data used"),     # live B: the summary of the APIs
]
# The "imprévu" node adds this sentence when the briefing is about another month: today's weather is then of no
# use in the chat, so it is not shown.
HORS_SUJET = "(Not sent to the AI"
# Yearly review (mois = 0): today's weather does not concern it either.
BILAN = ("# Annual review", "# Bilan annuel")
# AI note: in the chat, we keep only what it adds to the briefing, INTERPRETATION and SUGGESTIONS.
# FACTS repeats the briefing, PASSENGER MESSAGE is already in the briefing, SELF-CHECK is replaced by the automatic
# number check (number_check), which reads the full note. If the headings are not found,
# the note is shown in full.
DEBUT_NOTE = re.compile(r"^\W*2\W+(INTERPRETATION|INTERPRÉTATION)\b", re.I | re.M)
FIN_NOTE = re.compile(r"^\W*4\W+(PASSENGER|MESSAGE)\b", re.I | re.M)
MAX_SORTIE = 20000  # characters: beyond this, the answer is cut (Dify's chat stays readable)


def _titre(nom):
    return str(nom).replace("_", " ").strip().capitalize()


def _note_courte(note):
    debut = DEBUT_NOTE.search(note)
    if not debut:
        return note
    fin = FIN_NOTE.search(note, debut.end())
    return note[debut.start():fin.start() if fin else len(note)].strip()


def _lire(resultat):
    """Returns a dict of the tool's outputs, or None if it is not a JSON object."""
    if isinstance(resultat, dict):
        return resultat
    if isinstance(resultat, list):  # the tool's `json` output: a list of objects
        fusion = {}
        for el in resultat:
            if isinstance(el, dict):
                fusion.update(el)
        return fusion or None
    try:
        lu = json.loads(str(resultat or ""))
    except (TypeError, ValueError):
        return None
    return _lire(lu) if isinstance(lu, (dict, list)) else None


def _texte(valeur):
    if valeur is None:
        return ""
    if isinstance(valeur, str):
        return valeur.strip()
    return json.dumps(valeur, ensure_ascii=False, indent=2)


def main(resultat: str = "", message: str = "") -> dict:
    parties = [str(message or "").strip()] if str(message or "").strip() else []
    sorties = _lire(resultat)
    if sorties is None:
        brut = str(resultat or "").strip()
        parties.append(brut or "The workflow returned nothing. Please try again in a minute.")
    else:
        deja = set()
        avant = len(parties)
        for nom, titre in CONNUES:
            contenu = _texte(sorties.get(nom))
            if nom == "note_ia":
                contenu = _note_courte(contenu)
            if nom in ("imprevus", "donnees") and (
                    HORS_SUJET in contenu or _texte(sorties.get("fiche")).startswith(BILAN)):
                continue
            if contenu and contenu not in deja:  # imprevus and donnees can be the same text
                parties.append(f"### {titre}\n\n{contenu}" if titre else contenu)
                deja.add(contenu)
        for nom, valeur in sorties.items():
            if nom in dict(CONNUES):
                continue
            contenu = _texte(valeur)
            if contenu:
                parties.append(f"### {_titre(nom)}\n\n{contenu}")
        if len(parties) == avant:
            parties.append("The workflow ran but returned no text.")
    reponse = "\n\n".join(parties)
    if len(reponse) > MAX_SORTIE:
        reponse = reponse[:MAX_SORTIE] + "\n\n(cut: the full result is in the workflow logs)"
    return {"reponse": reponse}
