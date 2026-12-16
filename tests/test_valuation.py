"""The index must match The Economist's published figures (big-mac-full-index.csv).

tests/fixtures/economist-full-index-sample.csv holds their published values for the
three most recent releases.
"""

from pathlib import Path

import pandas as pd

from app.data_loader import get_data_path, load_bigmac_data
from app.valuation import add_valuation

FIXTURE = Path(__file__).parent / "fixtures" / "economist-full-index-sample.csv"


def test_matches_the_economist():
    ours = add_valuation(load_bigmac_data(get_data_path()))
    theirs = pd.read_csv(FIXTURE, parse_dates=["date"])
    merged = theirs.merge(ours, on=["date", "iso_a3"], suffixes=("_e", ""))
    assert len(merged) == len(theirs)
    for col in ["USD_raw", "EUR_raw", "USD_adjusted", "EUR_adjusted"]:
        diff = (merged[col] - merged[f"{col}_e"]).abs().dropna()
        assert diff.max() < 1e-4, col
