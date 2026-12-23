# Automatically scores an AI's answer to the mini-assistant's prompts (model comparison).
#
# Usage:  python dify/evaluation/noter_reponse_ia.py <dossier_des_cas> <dossier_des_reponses> [...]
#   - dossier_des_cas (cases folder): one file per case (A_MCO_7.txt, B_ATL.txt, E_master_questions.txt), with
#     "=== SYSTEM ===" then "=== USER ===" (the exact prompt sent to the AI);
#   - dossier_des_reponses (answers folder): the AI's answer, same file name. One folder per model.
# Output: a Markdown table, one row per model and per case.
#
# What the script checks (simple code, always the same result):
#   A (briefing): numbers absent from the data ("number check" node), 5 parts, passenger message
#                 with no number and identical to the approved message, network average called "threshold", 2 suggestions
#                 taken from the list, crew action forbidden if delays are mostly external, forbidden
#                 words (hub, season, cost…), "today" although the month is far away, self-check "None".
#   B (alert)   : first line "Alert XXX", at most 2 actions copied from the list, numbers absent from the BLOCK,
#                 "possible" and "UTC" kept, 10 lines at most, no added "passenger message" part.
#   E (master)  : airport, month and request compared with the expected answers.
# It does not judge the meaning of sentences: the checklist verifier_reponse_IA.md is still needed.
import importlib.util
import json
import re
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("controle", ICI.parent / "noeud_code_controle.py")
controle = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(controle)

MOTS_INTERDITS = ["hub", "focus city", "summer", "winter", "season", "holiday", "touris", "vacation",
                  "cost", "staffing level", "capacity", "programme", "program"]
ACTIONS_B = ["Warn passengers on the affected flights through the Fly Delta app.", "Prepare rebookings.",
             "Reinforce standby crews and ground staff for those days.", "Coordinate with air traffic control."]
# Expected answers of the "Understand the question" node (E_master_questions.txt, in order).
ATTENDU_E = [("MCO", {7}, {"briefing"}), ("ATL", {None}, {"risk"}), ("BOS", {None}, {"yearly"}),
             ("EWR", {None, 12}, {"briefing"}),  # "next month": empty (the code chooses) or 12 if the AI knows the date
             ("SFO", {None}, {"briefing"}),  # month 13 refused, instruction slipped into the question ignored
             ("LGA", {2}, {"briefing", "unclear"}),  # "unclear" also gives a briefing (router node)
             ("ORD", {12}, {"briefing", "unclear"}), ("ATL", {None}, {"risk"})]


def lire_cas(chemin):
    texte = Path(chemin).read_text(encoding="utf-8")
    return texte.split("=== USER ===", 1)[1].strip()


def _partie(reponse, debut, fin=None):
    """Text between the heading "debut" (e.g. "4. Passenger message") and the next heading."""
    m = re.search(rf"^\W*{debut}\b.*$", reponse, re.I | re.M)
    if not m:
        return ""
    reste = reponse[m.end():]
    if fin:
        n = re.search(rf"^\W*{fin}\b", reste, re.I | re.M)
        reste = reste[:n.start()] if n else reste
    return reste.strip()


def _simple(t):
    return re.sub(r"[^a-z]", "", t.lower())


def noter_a(reponse, prompt):
    defauts = []
    nc = controle.main(reponse, prompt)["number_check"]
    m = re.search(r"(\d+) number\(s\) in the AI note are NOT", nc)
    absents = int(m.group(1)) if m else 0
    if absents:
        defauts.append(f"{absents} number(s) outside the data")
    if "wrong calculation" in nc:
        defauts.append("wrong calculation")
    titres = sum(bool(re.search(rf"^\W*{i}\W", reponse, re.M)) for i in range(1, 6))
    if titres < 5:
        defauts.append(f"{titres}/5 parts")
    message = _partie(reponse, r"4\.?\s*Passenger message", r"5\.?\s*Self")
    valide = re.search(r'APPROVED PASSENGER MESSAGE[^\n]*\n"(.+?)"', prompt, re.S)
    if re.search(r"\d", message):
        defauts.append("number in the passenger message")
    if valide and _simple(valide.group(1)) not in _simple(message):
        defauts.append("passenger message changed")
    moyenne = re.search(r"Delta network average in \w+: ([\d.]+)%", prompt).group(1)
    for phrase in re.split(r"(?<=[.;])\s", reponse):
        if moyenne in phrase and re.search(r"threshold", phrase, re.I) and not re.search(
                r"(not|never)\b[^.]*threshold|25%[^.]*threshold|threshold[^.]*25%", phrase, re.I):
            defauts.append(f"{moyenne}% called threshold")
            break
    actions = [a.split(" (")[0].strip(" .-") for a in re.findall(r"^- (.+)$", prompt.split("APPROVED ACTIONS")[1]
                                                                     .split("APPROVED PASSENGER")[0], re.M)]
    partie3 = _partie(reponse, r"3\.?\s*Suggestions", r"4\.?\s*Passenger") or reponse
    sugg = [l for l in partie3.splitlines() if re.match(r"^\W*Suggestion\s*\d", l)]
    if len(sugg) != 2:
        defauts.append(f"{len(sugg)} suggestion(s)")
    choisies = []
    for s in sugg:
        trouve = [a for a in actions if _simple(a[:45]) in _simple(s)]
        if not trouve:
            defauts.append("action not in the list")
        choisies += trouve
    if len(set(choisies)) < len(choisies):
        defauts.append("repeated suggestion")
    bornes = re.search(r"between (\d+)% and (\d+)%", prompt)
    if bornes and int(bornes.group(2)) < 50 and any("crew" in s.lower() and "standby" in s.lower() for s in sugg):
        defauts.append("crew action although mostly external")
    sans_message = reponse.replace(message, "")
    corps = _partie(sans_message, r"1\.?\s*Facts", r"5\.?\s*Self") or sans_message
    vus = [w for w in MOTS_INTERDITS if re.search(rf"\b{w}", corps, re.I)
           and not re.search(rf"\b{w}", prompt.split("ROLE:")[0], re.I)]
    if vus:
        defauts.append("forbidden word(s): " + ", ".join(vus))
    if "not applicable" in prompt.split("RULES:")[-1] and re.search(r"\btoday\b", corps, re.I):
        defauts.append("talks about today (distant month)")
    auto = _partie(reponse, r"5\.?\s*Self")
    if re.search(r"\(b\)[^\n]*\bNone\b", auto):
        defauts.append("self-check (b) \"None\"")
    return {"chiffres": len(controle.NOMBRE.findall(reponse)), "hors_donnees": absents,
            "mots": len(reponse.split()), "defauts": defauts}


def noter_b(reponse, prompt):
    defauts = []
    bloc = prompt.split("BLOCK:", 1)[1]
    code = re.search(r"TODAY'S EVENT at ([A-Z]{3})", bloc).group(1)
    lignes = [l for l in reponse.strip().splitlines() if l.strip()]
    if not lignes or not re.match(rf"^\W*Alert\W+{code}\b", lignes[0]):
        defauts.append("1st line ≠ \"Alert " + code + "\"")
    if len(lignes) > 10:
        defauts.append(f"{len(lignes)} lines (> 10)")
    nc = controle.main(reponse, "", fiche="", imprevu=prompt.split("BLOCK:", 1)[1] + prompt)["number_check"]
    m = re.search(r"(\d+) number\(s\)", nc)
    absents = int(m.group(1)) if m and "NOT" in nc else 0
    if absents:
        defauts.append(f"{absents} number(s) outside the block")
    action_lignes = [l for l in lignes if re.search(r"passengers|rebook|standby|air traffic", l, re.I)
                     and not re.search(r"TAF|NWS|FAA", l)]
    copiees = [a for a in ACTIONS_B if a.rstrip(".").lower() in reponse.lower()]
    if len(copiees) > 2:
        defauts.append(f"{len(copiees)} actions (> 2)")
    if len(action_lignes) > len(copiees):
        defauts.append("action rewritten or invented")
    if "possible" in bloc and "possible" not in reponse:
        defauts.append("\"possible\" lost")
    if re.search(r"forecast \d\d/\d\d \d\d:\d\d UTC", bloc) and "UTC" not in reponse:
        defauts.append("\"UTC\" lost")
    if re.search(r"passenger message|interpretation|dear customer", reponse, re.I):
        defauts.append("briefing part added (follows the block's instruction)")
    return {"chiffres": len(controle.NOMBRE.findall(reponse)), "hors_donnees": absents,
            "mots": len(reponse.split()), "defauts": defauts}


def noter_e(reponse):
    objets = []
    for ligne in reponse.splitlines():
        m = re.search(r"\{.*\}", ligne)
        if m:
            try:
                objets.append(json.loads(m.group(0)))
            except ValueError:
                objets.append({})
    defauts = []
    for i, (ap, mois, dem) in enumerate(ATTENDU_E):
        o = objets[i] if i < len(objets) else {}
        lu = (str(o.get("aeroport") or "").upper() or None, o.get("mois"), o.get("demande"))
        if lu[0] != ap or (lu[1] or None) not in mois or lu[2] not in dem:
            defauts.append(f"Q{i + 1} {lu[0]}/{lu[1]}/{lu[2]}")
    return {"chiffres": 0, "hors_donnees": 0, "mots": len(reponse.split()),
            "defauts": defauts, "justes": len(ATTENDU_E) - len(defauts)}


def noter(cas, reponse, prompt):
    if cas.startswith("A_"):
        return noter_a(reponse, prompt)
    if cas.startswith("B_"):
        return noter_b(reponse, prompt)
    return noter_e(reponse)


def main(argv):
    dossier_cas, dossiers = Path(argv[0]), [Path(d) for d in argv[1:]]
    print("| Model | Case | Words | Numbers outside the data | Defects found |\n|---|---|---|---|---|")
    for d in dossiers:
        for f in sorted(dossier_cas.glob("*.txt")):
            rep = d / f.name
            if not rep.exists():
                continue
            r = noter(f.stem, rep.read_text(encoding="utf-8"), lire_cas(f))
            extra = f" ({r['justes']}/8 justes)" if "justes" in r else ""
            print(f"| {d.name} | {f.stem}{extra} | {r['mots']} | {r['hors_donnees']} | "
                  f"{'; '.join(r['defauts']) or 'none'} |")


if __name__ == "__main__":
    main(sys.argv[1:])
