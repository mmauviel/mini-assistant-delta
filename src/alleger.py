# Keeps only what the mini-assistant reads in Dify, so that the files stay under the size limit of
# Dify's HTTP requests (about 1 MB): the columns used and, for tracking, the Delta mainline flights.
# The mini-assistant gives exactly the same briefing with the full or the lightened files.
#
# Usage : python3 -I alleger.py --bts Airline_Delay_Cause.csv --suivi delta_monthly_airport_full.csv --out donnees
import argparse
from pathlib import Path

import pandas as pd

COLS_BTS = ["year", "month", "airport", "airport_name", "arr_flights", "arr_del15",
            "carrier_ct", "late_aircraft_ct", "nas_ct", "weather_ct", "arr_delay"]
COLS_SUIVI = ["year", "month", "airport", "scope", "Carrier_ct", "NAS_ct", "Weather_ct", "Security_ct",
              "Unresolved_ct", "NASDelay", "nas_min_wx_either"]


def alleger_bts(t: pd.DataFrame) -> pd.DataFrame:
    return t[COLS_BTS]


def alleger_suivi(t: pd.DataFrame) -> pd.DataFrame:
    return t.loc[t.scope == "mainline", COLS_SUIVI]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--bts", required=True, type=Path)
    ap.add_argument("--suivi", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    alleger_bts(pd.read_csv(a.bts)).to_csv(a.out / "Airline_Delay_Cause.csv", index=False)
    alleger_suivi(pd.read_csv(a.suivi)).to_csv(a.out / "suivi_mainline.csv", index=False)
    for f in ("Airline_Delay_Cause.csv", "suivi_mainline.csv"):
        print(f, (a.out / f).stat().st_size // 1024, "Ko")


if __name__ == "__main__":
    main()
