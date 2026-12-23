# Part 3, data pipeline: rebuilds the BTS "delay causes" file (Airline_Delay_Cause.csv) from the
# flight-by-flight files that fetch_bts.py downloads. These files have a fixed address on transtats.bts.gov, whereas
# the causes file is downloaded by hand through a form: rebuilding the second from the first makes it possible to
# download everything automatically each month.
#
# Usage:
#   python3 -I construire_fichier_bts.py --bts data/bts --depuis 2023-01 --out Airline_Delay_Cause.csv
# (--depuis: first month kept; fetch_bts.py also downloads the month before, only useful for aircraft tracking)
#
# Same definition as the BTS (flights operated by Delta, carrier DL):
#   arr_flights = flights scheduled to arrive (cancelled and diverted included); arr_del15 = flights arriving 15 min or more late;
#   *_ct = delayed flights split between the causes in proportion to their minutes; arr_cancelled, arr_diverted;
#   arr_delay = delay minutes of these flights (sum of minutes per cause, like the BTS arr_delay column).
# Checked on Jan. 2023 - Aug. 2026: same values as the BTS file, within one flight on a few rows.
import argparse
from pathlib import Path

import pandas as pd

COMPAGNIE = "DL"
MINUTES = {"CarrierDelay": "carrier_ct", "WeatherDelay": "weather_ct", "NASDelay": "nas_ct",
           "SecurityDelay": "security_ct", "LateAircraftDelay": "late_aircraft_ct"}
CLES = ["year", "month", "airport"]
NOMS = Path(__file__).resolve().parent / "noms_aeroports.csv"


def construire(vols: pd.DataFrame, noms: pd.DataFrame | None = None) -> pd.DataFrame:
    v = vols[vols.Operating_Airline == COMPAGNIE].copy()
    d = pd.to_datetime(v.FlightDate)
    v["year"], v["month"], v["airport"] = d.dt.year, d.dt.month, v.Dest
    g = v.groupby(CLES).agg(arr_flights=("Dest", "size"), arr_cancelled=("Cancelled", "sum"), arr_diverted=("Diverted", "sum"))
    late = v[(v.ArrDel15 == 1) & (v.Cancelled == 0) & (v.Diverted == 0)].copy()
    minutes = late[list(MINUTES)].fillna(0)
    parts = minutes.div(minutes.sum(axis=1), axis=0).fillna(0)  # no minutes reported: 0
    late[list(MINUTES.values())] = parts.to_numpy()
    late["arr_delay"] = minutes.sum(axis=1)
    m = late.groupby(CLES).agg(arr_del15=("Dest", "size"), arr_delay=("arr_delay", "sum"),
                               **{c: (c, "sum") for c in MINUTES.values()})
    t = g.join(m, how="left").fillna(0).reset_index()
    t.insert(2, "carrier", COMPAGNIE)
    t.insert(3, "carrier_name", "Delta Air Lines Inc.")
    t["airport_name"] = t.airport.map(dict(zip(noms.airport, noms.airport_name)) if noms is not None else {}).fillna(t.airport)
    cols = ["year", "month", "carrier", "carrier_name", "airport", "airport_name", "arr_flights", "arr_del15",
            "carrier_ct", "weather_ct", "nas_ct", "security_ct", "late_aircraft_ct", "arr_cancelled", "arr_diverted", "arr_delay"]
    t = t[cols]
    num = cols[6:]
    t[num] = t[num].astype(float).round(2)
    return t.sort_values(["year", "month", "airport"], ascending=[False, False, True])


def main() -> None:
    ap = argparse.ArgumentParser(description="Rebuilds Airline_Delay_Cause.csv from the BTS flight-by-flight files")
    ap.add_argument("--bts", required=True, type=Path, help="folder of the bts_YYYY_MM.parquet files (output of fetch_bts.py)")
    ap.add_argument("--depuis", help="first month kept, YYYY-MM (default: all)")
    ap.add_argument("--out", required=True, type=Path)
    a = ap.parse_args()
    fichiers = sorted(a.bts.glob("bts_*.parquet"))
    if not fichiers:
        raise SystemExit(f"no bts_*.parquet file in {a.bts}")
    colonnes = ["FlightDate", "Operating_Airline", "Dest", "ArrDel15", "Cancelled", "Diverted", *MINUTES]
    vols = pd.concat([pd.read_parquet(f, columns=colonnes) for f in fichiers], ignore_index=True)
    noms = pd.read_csv(NOMS) if NOMS.exists() else None
    t = construire(vols, noms)
    if a.depuis:
        y, m = map(int, a.depuis.split("-"))
        t = t[(t.year > y) | ((t.year == y) & (t.month >= m))]
    t.to_csv(a.out, index=False)
    print(f"{len(t)} rows written to {a.out}")


if __name__ == "__main__":
    main()
