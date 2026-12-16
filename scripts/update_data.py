"""Refresh the Big Mac data from The Economist and rebuild every derived file.

    python scripts/update_data.py            # download the latest source data, then rebuild
    python scripts/update_data.py --offline  # rebuild from the CSV already in data/

Writes:
- data/big-mac-source-data.csv       source prices, exchange rates and GDP (used by the API)
- data/big-mac-index.csv             raw and GDP-adjusted index for USD, EUR, GBP, JPY, CNY
- data/tableau/big-mac-tableau.csv   one row per country and date, ready for the Tableau dashboard
- docs/data.json                     compact data for the web page
- docs/index.html                    the web page itself (GitHub Pages)

Source: github.com/TheEconomist/big-mac-data (MIT licence).
"""

from __future__ import annotations

import json
import sys
import urllib.request
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.valuation import BASE_CURRENCIES, add_valuation  # noqa: E402
from scripts.build_site import build as build_site  # noqa: E402

SOURCE_URL = ("https://raw.githubusercontent.com/TheEconomist/big-mac-data/"
              "master/source-data/big-mac-source-data-v2.csv")
SOURCE = ROOT / "data" / "big-mac-source-data.csv"


def download() -> None:
    print(f"Downloading {SOURCE_URL}")
    with urllib.request.urlopen(SOURCE_URL, timeout=60) as resp:
        SOURCE.write_bytes(resp.read())


def build() -> pd.DataFrame:
    df = pd.read_csv(SOURCE, parse_dates=["date"])
    df["dollar_price"] = df["local_price"] / df["dollar_ex"]
    df = add_valuation(df).sort_values(["date", "iso_a3"]).reset_index(drop=True)

    cols = ["date", "iso_a3", "currency_code", "name", "local_price", "dollar_ex", "dollar_price",
            "GDP_dollar", "GDP_bigmac", "adj_price"]
    cols += [f"{c}_raw" for c in BASE_CURRENCIES] + [f"{c}_adjusted" for c in BASE_CURRENCIES]
    out = df[cols].copy()
    out["date"] = out["date"].dt.strftime("%Y-%m-%d")
    out.round(5).to_csv(ROOT / "data" / "big-mac-index.csv", index=False)

    # Tableau: same rows, friendlier names, valuations in percent
    tab = out[["date", "name", "iso_a3", "currency_code", "local_price", "dollar_price",
               "dollar_ex", "USD_raw", "EUR_raw", "USD_adjusted", "EUR_adjusted"]].copy()
    for c in ["USD_raw", "EUR_raw", "USD_adjusted", "EUR_adjusted"]:
        tab[c] = (tab[c] * 100).round(1)
    tab.columns = ["Date", "Country", "ISO3", "Currency", "Local price", "Price in USD",
                   "USD exchange rate", "Valuation vs USD (%)", "Valuation vs EUR (%)",
                   "GDP-adjusted vs USD (%)", "GDP-adjusted vs EUR (%)"]
    (ROOT / "data" / "tableau").mkdir(exist_ok=True)
    tab.to_csv(ROOT / "data" / "tableau" / "big-mac-tableau.csv", index=False)

    # Web page: columnar JSON, rounded
    web = out[["date", "iso_a3", "name", "currency_code", "local_price", "dollar_price",
               "USD_raw", "EUR_raw", "USD_adjusted", "EUR_adjusted"]]
    payload = {c: [None if pd.isna(v) else (round(v, 4) if isinstance(v, float) else v)
                   for v in web[c].tolist()] for c in web.columns}
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs" / "data.json").write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")),
                                             encoding="utf-8")
    return df


if __name__ == "__main__":
    if "--offline" not in sys.argv:
        download()
    df = build()
    build_site()
    latest = df["date"].max()
    print(f"{len(df)} rows, {df['iso_a3'].nunique()} countries, latest release {latest:%Y-%m-%d}")
