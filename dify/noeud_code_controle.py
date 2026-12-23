# Dify "Code" node "number check": spots numbers invented by the AI (hallucinations).
# To place after the LLM of workflow A (and C if wanted). No AI: simple code, so always the same result.
#
# Principle: the instruction tells the AI to use only the numbers in DATA, or a difference between two of them
# with the calculation written out ("17.6 - 15.8 = 1.8 points"). The node picks up each number in the AI note and checks:
#   - that it appears in DATA (the start of the prompt, before "ROLE:", not the instructions and their examples), in the
#     briefing or in today's live-event block;
#   - for a difference written "a - b = c": that a and b are in the data and that the result c is correct.
# A missing number or a wrong calculation is flagged, with the line where it appears.
# It does not judge the meaning of sentences: a correct number misinterpreted is not spotted. The checklist
# verifier_reponse_IA.md is still needed.
#
# Inputs: ia (LLM / text), prompt (calcul / prompt), fiche (calcul / fiche, optional),
#         imprevu (imprévu / imprevu, optional: only if it is sent to the AI).
# Output: number_check (text in English). In the "Delta Flight IQ" master, adding this output to A's End node
#         is enough: it shows up on its own under the heading "Number check".
import re

# Number: 36.2, 1,8 (French decimal comma), 25, 2026… Signs and % are ignored ("+3.7 pt" = 3.7).
NOMBRE = re.compile(r"(?<![\w.])(\d+(?:[.,]\d+)?)(?![\w])")
# Difference written by the AI: "17.6 - 15.8 = 1.8".
DIFFERENCE = re.compile(r"(\d+(?:[.,]\d+)?)\s*[-\u2212\u2013]\s*(\d+(?:[.,]\d+)?)\s*=\s*([-\u2212\u2013+]?\d+(?:[.,]\d+)?)")
# Part or list numbers at the start of a line ("1. FACTS", "**2. Interpretation**", "### 3)"), not to be checked.
NUMERO_DE_LISTE = re.compile(r"^\s*(?:[-*#_]+\s*)?\(?\d{1,2}[.)]\s")

# Thresholds written in the instructions themselves, which the AI must quote: "the range is entirely above 50%".
SEUILS_DES_CONSIGNES = {"50"}


def _normal(n):
    n = n.replace(",", ".")
    if "." in n:
        n = n.rstrip("0").rstrip(".")
    return n.lstrip("0") or "0"


def _nombres(texte):
    return {_normal(n) for n in NOMBRE.findall(texte or "")}


def _valeur(n):
    signe = -1 if n[:1] in "-\u2212\u2013" else 1
    return signe * float(n.lstrip("+-\u2212\u2013").replace(",", "."))


def main(ia: str = "", prompt: str = "", fiche: str = "", imprevu: str = "") -> dict:
    donnees = str(prompt or "").split("ROLE:", 1)[0]  # DATA only, without the examples of the instructions
    connus = _nombres(donnees) | _nombres(fiche) | _nombres(imprevu) | SEUILS_DES_CONSIGNES
    total, absents, faux = 0, [], []
    for ligne in str(ia or "").splitlines():
        for a, b, c in DIFFERENCE.findall(ligne):
            if _normal(a) in connus and _normal(b) in connus:
                if abs(_valeur(a) - _valeur(b) - _valeur(c)) <= 0.051:
                    connus = connus | {_normal(c.lstrip("+-\u2212\u2013"))}  # correct difference between two DATA numbers: allowed
                else:
                    faux.append(f"{a} - {b} = {c}")
        a_lire = NUMERO_DE_LISTE.sub(" ", ligne, count=1)
        # "Suggestion 1", "Suggestions 1 and 2", "DATA line 8", "sentence (3)": numbering, not figures
        a_lire = re.sub(r"\b(Suggestions?|line|lines|sentence|sentences|part|section)\s+\(?\d{1,2}\)?(?:\s*(?:and|,|-)\s*\d{1,2})?", r"\1", a_lire, flags=re.I)
        for brut in NOMBRE.findall(a_lire):
            total += 1
            if _normal(brut) not in connus:
                absents.append((brut, ligne.strip()))
    if not str(ia or "").strip():
        return {"number_check": "Number check: no AI note to check."}
    if faux:
        absents = [(c.split("= ")[1], f"wrong calculation: {c}") for c in faux] + absents
    if not absents:
        return {"number_check": f"Number check: all {total} numbers in the AI note are in the data. "
                                f"Still check the meaning with the checklist."}
    vus, lignes = set(), []
    for brut, ligne in absents:
        if brut in vus:
            continue
        vus.add(brut)
        lignes.append(f"- {brut} in: \"{ligne[:160]}\"")
    return {"number_check": (f"Number check: {len(vus)} number(s) in the AI note are NOT in the data. "
                             f"The AI may have computed or invented them: check or remove before use.\n"
                             + "\n".join(lignes))}
