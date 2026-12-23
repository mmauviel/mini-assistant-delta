# Tests of the "calcul" and "rappel" nodes: English is the default language, French is still possible.
import importlib.util
from pathlib import Path

ICI = Path(__file__).resolve().parents[1]
DONNEES = ICI.parent / "donnees"


def charger(nom):
    spec = importlib.util.spec_from_file_location(nom, ICI / f"{nom}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


calcul = charger("noeud_code_calcul")
rappel = charger("noeud_code_rappel")
BTS = (DONNEES / "Airline_Delay_Cause.csv").read_text(encoding="utf-8")
SUIVI = (DONNEES / "suivi_mainline.csv").read_text(encoding="utf-8")


def test_fiche_en_anglais_par_defaut():
    out = calcul.main(BTS, SUIVI, "MCO", 7)
    assert out["fiche"].startswith("# Operational briefing: MCO, July")
    assert "Write your whole answer in English" in out["prompt"]
    assert calcul.main(BTS, SUIVI, "MCO", 7, "")["fiche"] == out["fiche"]
    assert calcul.main(BTS, SUIVI, "MCO", 0)["fiche"].startswith("# Annual review: MCO")
    assert calcul.main(BTS, SUIVI, "MCO", 13)["fiche"].startswith("The month must be")


def test_fiche_en_francais_sur_demande():
    out = calcul.main(BTS, SUIVI, "MCO", 7, "fr")
    assert out["fiche"].startswith("# Fiche opérationnelle : MCO, juillet")
    assert "Write your whole answer in French" in out["prompt"]
    assert calcul.main(BTS, SUIVI, "MCO", 13, "fr")["fiche"].startswith("Le mois doit")


def test_rappel_en_anglais_par_defaut():
    avril = rappel.main("MCO", "2027-04-01")
    assert avril["mois_cible"] == 7 and avril["annuel"] == "non"
    assert avril["objet"] == "Delta mini-assistant: prepare July at MCO"
    assert avril["message"].startswith("Hello") and "yearly calendar" not in avril["message"]
    octobre = rappel.main(" mco ", "2026-10-01")
    assert octobre["mois_cible"] == 1 and octobre["annuel"] == "oui" and "yearly calendar" in octobre["message"]
    francais = rappel.main("MCO", "2027-04-01", "fr")
    assert francais["objet"] == "Mini-assistant Delta : préparer juillet à MCO" and francais["message"].startswith("Bonjour")


def test_mois_normal_et_aucune_hausse():
    fevrier = calcul.main(BTS, SUIVI, "MCO", 2)  # MCO in February: below 25% every year, no cause rising
    assert "**Normal month**: above 25% in 0 year(s) out of 4" in fevrier["fiche"]
    assert "No cause rises above the airport's average this month." in fevrier["fiche"]
    assert "Cause rising most" not in fevrier["fiche"] and "One-off" not in fevrier["fiche"]
    assert "Disruption level: normal" in fevrier["prompt"] and "Cause rising most: none" in fevrier["prompt"]
    assert "If there is no such block" in fevrier["prompt"]
    assert "**Mois normal**" in calcul.main(BTS, SUIVI, "MCO", 2, "fr")["fiche"]
    juillet = calcul.main(BTS, SUIVI, "MCO", 7)
    assert "**Recurring disruption**" in juillet["fiche"] and "Cause rising most: **airline**" in juillet["fiche"]


def test_rappel_mois_normal():
    assert "Normal month" in rappel.main("MCO", "2026-11-01")["message"]
    assert "Mois normal" in rappel.main("MCO", "2026-11-01", "fr")["message"]


def test_autant_de_suggestions_que_d_actions():
    fevrier = calcul.main(BTS, SUIVI, "MCO", 2)["prompt"]  # a single approved action
    assert "SUGGESTIONS – exactly 1 (there is only one approved action: do not repeat it)" in fevrier
    assert "The suggestion applies in real time" in fevrier
    juillet = calcul.main(BTS, SUIVI, "MCO", 7)["prompt"]
    assert "SUGGESTIONS – exactly 2, most useful first" in juillet and "Both suggestions are part of a plan" in juillet


def test_action_de_repli_sans_chiffre_et_mots_simples():
    # E-mail of 1 November (MCO, February): "– 0.5%" at the end of the suggestion and "wholely" in the interpretation.
    fevrier = calcul.main(BTS, SUIVI, "MCO", 2)["prompt"]
    assert "fallback action: no cause rises" in fevrier and "addresses: extreme weather" not in fevrier
    assert "a fallback action addresses no rising cause, so it gets no number" in fevrier
    assert "no suggestion is repeated" in fevrier
    assert "entirely above 50%" in fevrier and "whole range" not in fevrier
    juillet = calcul.main(BTS, SUIVI, "MCO", 7)["prompt"]  # a real increase: the suggestion keeps its number
    assert "[timing] – [the number from DATA it addresses]" in juillet and "fallback" not in juillet


def test_consignes_sans_mot_a_recopier():
    # On-demand briefing, MCO July: the AI had written "quoting 60%" and 8 facts instead of 3 to 5.
    juillet = calcul.main(BTS, SUIVI, "MCO", 7)["prompt"]
    assert "quoting the" not in juillet and "never write the word \"quoting\"" in juillet
    assert "3 to 5 bullet points, never more" in juillet


# --- cost of delays (arr_delay column) -------------------------------------------------------------------------------

def _avec_minutes(minutes_par_an):
    """BTS file reduced to MCO in July, with the arr_delay column (minutes) given for each year."""
    lignes = ["year,month,airport,airport_name,arr_flights,arr_del15,carrier_ct,late_aircraft_ct,nas_ct,weather_ct,arr_delay"]
    for y, mn in minutes_par_an.items():
        lignes.append(f'{y},7,MCO,"Orlando, FL: Orlando International",1000,300,100,80,100,20,{mn}')
        lignes.append(f'{y},1,MCO,"Orlando, FL: Orlando International",1000,100,40,20,30,10,1000')
    return "\n".join(lignes)


def test_cout_des_retards_dans_la_fiche():
    fiche = calcul.main(_avec_minutes({2024: 40000, 2025: 60000}), "", "MCO", 7)["fiche"]
    # average 50,000 min × $98.41 = $4.92 M; maximum 60,000 min in 2025 = $5.90 M
    assert "Estimated cost of arrival delays in July: about $4.9 M per year on average, up to $5.9 M in 2025" in fiche
    assert "$98.41 per minute, A4A 2025" in fiche
    fr = calcul.main(_avec_minutes({2024: 40000, 2025: 60000}), "", "MCO", 7, "fr")["fiche"]
    assert "environ 4,9 M $ par an en moyenne, jusqu'à 5,9 M $ en 2025" in fr


def test_cout_dans_le_bilan_annuel():
    fiche = calcul.main(_avec_minutes({2024: 40000, 2025: 60000}), "", "MCO", 0)["fiche"]
    assert "Delay cost / year |" in fiche and "| $4.9 M |" in fiche and "| $98 k |" in fiche
    assert "about $5.0 M per year at MCO, including $4.9 M (98%) in the months to prepare" in fiche


def test_sans_colonne_arr_delay_pas_de_cout():
    # data published before the column was added: the briefing stays the same as before
    import csv
    import io
    lignes = list(csv.reader(io.StringIO(BTS)))
    if "arr_delay" in lignes[0]:
        i = lignes[0].index("arr_delay")
        lignes = [l[:i] + l[i + 1:] for l in lignes]
    sortie = io.StringIO()
    csv.writer(sortie).writerows(lignes)
    sans = sortie.getvalue()
    assert "cost" not in calcul.main(sans, SUIVI, "MCO", 7)["fiche"].lower()
    assert "Delay cost" not in calcul.main(sans, SUIVI, "MCO", 0)["fiche"]


# Fixes after the AI comparison (15 November 2026, docs/COMPARAISON_IA.md)
import csv
import re

AEROPORTS = sorted({r["airport"] for r in csv.DictReader(open(DONNEES / "Airline_Delay_Cause.csv", encoding="utf-8"))})


def _actions(prompt):
    return re.findall(r"^- (.+)$", prompt.split("APPROVED ACTIONS")[1].split("APPROVED PASSENGER")[0], re.M)


def test_retards_externes_pas_d_action_equipage_et_action_systeme_aerien():
    vus = 0
    for ap in AEROPORTS:
        for mois in range(1, 13):
            prompt = calcul.main(BTS, SUIVI, ap, mois)["prompt"]
            bornes = re.search(r"Delta controls[^:]*: between (\d+)% and (\d+)%", prompt)
            if not bornes or int(bornes.group(2)) >= 50:
                continue
            vus += 1
            actions = _actions(prompt)
            assert not any(a.startswith("Reinforce standby crews") for a in actions), (ap, mois)
            assert any(a.startswith("Prepare rebookings") for a in actions), (ap, mois)
            assert "do not choose crew" not in prompt  # no more rule impossible to follow
    assert vus > 50


def test_exemple_de_difference_juste_avec_les_chiffres_arrondis():
    for ap in ("LGA", "MCO", "ATL", "SFO", "BOS"):
        for mois in range(1, 13):
            a, b, c = re.search(r"for example: ([\d.]+) - ([\d.]+) = (-?[\d.]+) points",
                                calcul.main(BTS, SUIVI, ap, mois)["prompt"]).groups()
            assert abs(float(a) - float(b) - float(c)) < 0.001, (ap, mois, a, b, c)


def test_definition_ponctuelle_couvre_deux_annees_non_consecutives():
    prompt = calcul.main(BTS, SUIVI, "MCO", 7)["prompt"]
    assert "one-off = one year, or two years that are not in a row" in prompt
    assert "one-off = a single year" not in prompt and "one-off = a single year" not in calcul.main(BTS, SUIVI, "MCO", 0)["prompt"]
    assert "never by a line number" in prompt


def test_chaque_suggestion_sur_sa_ligne():
    # Gemini 3.5 wrote the 2 suggestions on a single line (comparison of 15 November 2026)
    assert 'start a new line before "Suggestion 2"' in calcul.main(BTS, SUIVI, "MCO", 7)["prompt"]
