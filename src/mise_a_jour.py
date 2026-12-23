# Monthly update of the mini-assistant's data, run by GitHub Actions (.github/workflows/donnees.yml).
# Runs the data pipeline and publishes the two files Dify reads in the repository's donnees/ folder.
#
#   1. fetch_bts.py: BTS flights, month by month, up to the latest published month (the BTS publishes about 2 months later)
#   2. construire_fichier_bts.py: the delay-cause file, rebuilt from the flights
#   3. fetch_weather.py: hourly weather for each airport (downloaded again in full, to include the latest month)
#   4. trace_root_cause.py, weather_join.py, construire_suivi_mensuel.py: aircraft tracking and weather
#   5. alleger.py: the columns Dify reads, in donnees/
#
# Usage: python3 -I src/mise_a_jour.py --data data --publie donnees
import argparse
import datetime as dt
import shutil
import subprocess
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent
DEBUT_VOLS = (2022, 12)  # December 2022 is only used to link the flights of 1 January 2023 to their previous flight
DEBUT_FICHIER = "2023-01"
ATTENTE_MAX = 4  # months: beyond this, a month missing from the BTS is a real error, not a month not yet published


def lancer(script, *args):
    print(">", script, *args, flush=True)
    subprocess.run([sys.executable, "-I", str(SRC / script), *map(str, args)], check=True)


def mois_suivant(y, m):
    return (y + 1, 1) if m == 12 else (y, m + 1)


def ecart_mois(a, b):
    return (b[0] - a[0]) * 12 + b[1] - a[1]


def telecharger_vols(dossier: Path, aujourd_hui: dt.date):
    """Downloads the missing months; stops at the first month not yet published. Returns the latest month available."""
    courant, dernier = DEBUT_VOLS, None
    fin = (aujourd_hui.year, aujourd_hui.month)
    while ecart_mois(courant, fin) > 0:
        y, m = courant
        if not (dossier / f"bts_{y}_{m:02d}.parquet").exists():
            try:
                lancer("fetch_bts.py", "--start", f"{y}-{m:02d}", "--end", f"{y}-{m:02d}", "--out", dossier)
            except subprocess.CalledProcessError:
                if ecart_mois(courant, fin) <= ATTENTE_MAX:
                    print(f"{y}-{m:02d}: not yet published by the BTS, stopping at the previous month", flush=True)
                    break
                raise
        dernier, courant = courant, mois_suivant(*courant)
    if dernier is None:
        raise SystemExit("no month of flights available")
    return dernier


def main() -> None:
    ap = argparse.ArgumentParser(description="Monthly update of the mini-assistant's data")
    ap.add_argument("--data", required=True, type=Path, help="working folder (large files, not published)")
    ap.add_argument("--publie", required=True, type=Path, help="published folder that Dify reads")
    a = ap.parse_args()
    bts, meteo, out = a.data / "bts", a.data / "weather", a.data / "out"
    for d in (bts, out):
        d.mkdir(parents=True, exist_ok=True)

    y, m = telecharger_vols(bts, dt.date.today())
    fin_meteo = "{}-{:02d}-01".format(*mois_suivant(y, m))
    print(f"Latest BTS month: {y}-{m:02d}", flush=True)

    lancer("construire_fichier_bts.py", "--bts", bts, "--depuis", DEBUT_FICHIER, "--out", out / "Airline_Delay_Cause.csv")
    shutil.rmtree(meteo, ignore_errors=True)  # the weather files stop at the old end date
    lancer("fetch_weather.py", "--airports-csv", out / "Airline_Delay_Cause.csv",
           "--start", "{}-{:02d}-01".format(*DEBUT_VOLS), "--end", fin_meteo, "--out", meteo)
    lancer("trace_root_cause.py", "--bts", bts, "--out", out, "--first-month", DEBUT_FICHIER)
    lancer("weather_join.py", "--flights", out / "flights_root_causes.parquet", "--weather", meteo, "--out", out)
    lancer("construire_suivi_mensuel.py", "--vols", out / "flights_root_causes_weather.parquet",
           "--out", out / "delta_monthly_airport_full.csv")
    lancer("alleger.py", "--bts", out / "Airline_Delay_Cause.csv", "--suivi", out / "delta_monthly_airport_full.csv",
           "--out", a.publie)
    (a.publie / "mise_a_jour.txt").write_text(
        f"BTS data from January 2023 to {m:02d}/{y}, updated on {dt.date.today().isoformat()}.\n", encoding="utf-8")


if __name__ == "__main__":
    main()
