# Dify "Code" node "rappel" (reminder): the scheduled workflow of the 1st of each month (Schedule trigger).
# It calculates the month to prepare (3 months ahead) and writes the start of the e-mail sent to the manager with that month's briefing.
# In October, it also asks for the yearly review (mois = 0), because that is when the FAA slots and the
# following summer's schedule are decided.
#
# Benchmarks (research of 6 November 2026): flight schedule almost final about 100 days before (American),
# summer ground staff hired 3 to 4 months before, FAA summer slot file due in October.
#
# Inputs: aeroport (IATA code, for the text); langue ("en" by default, "fr");
#         aujourd_hui (ISO date, only for tests; empty = today).
# Outputs: mois_cible (number, 1 to 12), mois_annuel (always 0, for the yearly review Code node),
#          annuel ("oui" in October), objet and message (start of the e-mail, in English by default).
from datetime import datetime, timezone

MOIS_FR = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet",
           "août", "septembre", "octobre", "novembre", "décembre"]
MOIS_EN = ["January", "February", "March", "April", "May", "June", "July",
           "August", "September", "October", "November", "December"]
AVANCE = 3  # months


def main(aeroport: str = "", aujourd_hui: str = "", langue: str = "en") -> dict:
    jour = datetime.fromisoformat(aujourd_hui) if aujourd_hui else datetime.now(timezone.utc)
    ap = "".join(ch for ch in (aeroport or "").upper() if ch.isalpha())[:3]
    cible = (jour.month - 1 + AVANCE) % 12 + 1
    annuel = jour.month == 10
    if (langue or "").strip().lower().startswith("fr"):
        nom = MOIS_FR[cible - 1]
        objet = f"Mini-assistant Delta : préparer {nom} à {ap}"
        message = (f"Bonjour,\n\nVoici la fiche de {nom} pour {ap}. C'est le moment de préparer ce mois : le programme des vols "
                   f"est presque définitif environ 100 jours avant, et les renforts au sol se recrutent 3 à 4 mois avant.\n\n"
                   f"Si la fiche indique « Mois normal », aucune préparation particulière n'est nécessaire.\n\n"
                   f"La fiche est calculée par le code. La note de l'IA, en dessous, est une proposition à vérifier avec la checklist "
                   f"avant d'agir.")
        if annuel:
            message += ("\n\nVous recevrez aussi le bilan annuel dans un second mail : les mois difficiles de l'année prochaine. "
                        "Les créneaux FAA et le programme de l'été se décident maintenant.")
        message += "\n\nCe message est envoyé automatiquement le 1er de chaque mois."
    else:
        nom = MOIS_EN[cible - 1]
        objet = f"Delta mini-assistant: prepare {nom} at {ap}"
        message = (f"Hello,\n\nHere is the {nom} briefing for {ap}. Now is the time to prepare this month: the flight schedule "
                   f"is almost final about 100 days ahead, and extra ground staff are hired 3 to 4 months ahead.\n\n"
                   f"If the briefing says \"Normal month\", no special preparation is needed.\n\n"
                   f"The briefing is computed by our code. The AI note below is a suggestion: check it with the checklist "
                   f"before acting.")
        if annuel:
            message += ("\n\nYou will also receive the yearly calendar in a second email: next year's difficult months. "
                        "FAA slots and the summer schedule are decided now.")
        message += "\n\nThis message is sent automatically on the 1st of each month."
    return {"mois_cible": cible, "mois_annuel": 0, "annuel": "oui" if annuel else "non",
            "objet": objet, "message": message}
