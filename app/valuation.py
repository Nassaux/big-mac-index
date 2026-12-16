"""
Valuation Module
Computes the Big Mac index itself: how over- or undervalued each currency is.

Two versions, following The Economist's published methodology
(github.com/TheEconomist/big-mac-data, data-generator-v3.R):

- Raw index: compare the dollar price of a Big Mac with its price in the base
  country. +20% means the currency looks 20% overvalued against the base.
- GDP-adjusted index: richer countries have higher labour costs, so burgers cost
  more there for reasons unrelated to the exchange rate. For each date, regress
  dollar prices on GDP per person (at Big Mac PPP) and compare each price with
  the price expected for that income level.

tests/test_valuation.py checks both against The Economist's published figures.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

BASE_CURRENCIES = ["USD", "EUR", "GBP", "JPY", "CNY"]
# Reference country for each base currency (several countries share the euro or the dollar)
BASE_COUNTRY = {"USD": "USA", "EUR": "EUZ", "GBP": "GBR", "JPY": "JPN", "CNY": "CHN"}

# Countries used in the GDP regression (same list as The Economist)
REGRESSION_COUNTRIES = {
    "ARG", "AUS", "BRA", "GBR", "CAN", "CHL", "CHN", "CZE", "DNK",
    "EGY", "EUZ", "HKG", "HUN", "IDN", "ISR", "JPN", "MYS", "MEX",
    "NZL", "NOR", "PER", "PHL", "POL", "RUS", "SAU", "SGP", "ZAF",
    "KOR", "SWE", "CHE", "TWN", "THA", "TUR", "USA", "COL", "PAK",
    "IND", "AUT", "BEL", "NLD", "FIN", "FRA", "DEU", "IRL", "ITA",
    "PRT", "ESP", "GRC", "EST",
}
ADDONS_2021 = {
    "ARE", "CRI", "LKA", "UKR", "URY", "VNM", "GTM", "HND", "NIC",
    "AZE", "BHR", "HRV", "JOR", "KWT", "MDA", "OMN", "QAT", "ROU",
    "SVK", "SVN", "LVA", "LTU",
}
ADDONS_2026 = {"BGR"}


def _in_regression(iso: pd.Series, date: pd.Series) -> pd.Series:
    return (
        iso.isin(REGRESSION_COUNTRIES)
        | (iso.isin(ADDONS_2021) & (date >= "2021-01-01"))
        | (iso.isin(ADDONS_2026) & (date >= "2026-07-01"))
    )


def add_raw_index(df: pd.DataFrame) -> pd.DataFrame:
    """Add `<CUR>_raw` columns: dollar price relative to the base country's, minus 1."""
    df = df.copy()
    for cur in BASE_CURRENCIES:
        base = df[df["iso_a3"] == BASE_COUNTRY[cur]].set_index("date")["dollar_price"]
        df[f"{cur}_raw"] = df["dollar_price"] / df["date"].map(base) - 1
    return df


def add_adjusted_index(df: pd.DataFrame) -> pd.DataFrame:
    """Add `adj_price` and `<CUR>_adjusted` columns (GDP-adjusted index).

    Only countries in The Economist's regression set get an adjusted value;
    the others stay NaN, as in the published data.
    """
    df = df.copy()
    df["GDP_bigmac"] = np.nan
    df["adj_price"] = np.nan
    eligible = (df["GDP_local"] > 0) & _in_regression(df["iso_a3"], df["date"])

    for date, g in df[eligible].groupby("date"):
        us = g[g["iso_a3"] == "USA"]
        if us.empty or len(g) < 5:
            continue
        # GDP per person converted at the Big Mac exchange rate
        gdp_bigmac = g["GDP_local"] / (g["local_price"] / us["local_price"].iloc[0])
        slope, intercept = np.polyfit(gdp_bigmac, g["dollar_price"], 1)
        df.loc[g.index, "GDP_bigmac"] = gdp_bigmac
        df.loc[g.index, "adj_price"] = intercept + slope * gdp_bigmac

    ratio = df["dollar_price"] / df["adj_price"]
    for cur in BASE_CURRENCIES:
        base = df[(df["iso_a3"] == BASE_COUNTRY[cur]) & df["adj_price"].notna()].set_index("date")
        base_ratio = base["dollar_price"] / base["adj_price"]
        df[f"{cur}_adjusted"] = ratio / df["date"].map(base_ratio) - 1
    return df


def add_valuation(df: pd.DataFrame) -> pd.DataFrame:
    """Raw and GDP-adjusted index for every base currency."""
    return add_adjusted_index(add_raw_index(df))


def verdict(value: float, base: str) -> str:
    """Plain-English reading of an index value."""
    if pd.isna(value):
        return "No valuation available"
    if abs(value) < 0.05:
        return f"Roughly fairly valued against the {base}"
    direction = "overvalued" if value > 0 else "undervalued"
    return f"{abs(value):.0%} {direction} against the {base}"
