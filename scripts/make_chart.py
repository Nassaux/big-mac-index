"""Draw the README chart for the latest release (images/big-mac-index-latest.png).

    python scripts/make_chart.py

Needs matplotlib (in requirements-dev.txt). Run after scripts/update_data.py.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
BG, INK, INK2 = "#fbf8f1", "#1d1d1b", "#5f5e5a"
UNDER, OVER, HIGHLIGHT = "#6f9fd8", "#e58b7f", "#e8a317"
ALWAYS_SHOW = ["EUZ", "ESP", "GBR", "JPN", "CHN"]   # reference points between the extremes
HIGHLIGHTED = {"EUZ", "ESP"}


def make_chart(out: Path | None = None) -> Path:
    df = pd.read_csv(ROOT / "data" / "big-mac-index.csv")
    latest = df["date"].max()
    snap = df[(df["date"] == latest) & df["USD_raw"].notna()].sort_values("USD_raw")
    sel = (pd.concat([snap.head(8), snap[snap["iso_a3"].isin(ALWAYS_SHOW)], snap.tail(8)])
           .drop_duplicates("iso_a3").sort_values("USD_raw"))

    fig, ax = plt.subplots(figsize=(8.5, 7.4), dpi=150)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    colors = [HIGHLIGHT if iso in HIGHLIGHTED else (UNDER if v < 0 else OVER)
              for iso, v in zip(sel["iso_a3"], sel["USD_raw"])]
    labels = sel["name"].replace({"Euro area": "Euro area (avg)"})
    ax.barh(labels, sel["USD_raw"] * 100, color=colors, height=0.7)
    for y, (v, p) in enumerate(zip(sel["USD_raw"] * 100, sel["dollar_price"])):
        ax.text(v + (1.2 if v >= 0 else -1.2), y, f"{v:+.0f}%  (${p:.2f})", va="center",
                ha="left" if v >= 0 else "right", fontsize=8.5, color=INK)
    ax.axvline(0, color=INK2, lw=1)
    ax.set_xlim(-85, 72)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.tick_params(axis="y", length=0, labelsize=9.5)
    ax.tick_params(axis="x", labelsize=8.5, colors=INK2)
    ax.xaxis.set_major_formatter(lambda x, _: f"{x:+.0f}%")

    when = pd.Timestamp(latest).strftime("%B %Y")
    fig.text(0.015, 0.965, f"Big Mac index vs the US dollar, {when}", fontsize=13, fontweight="bold", color=INK)
    fig.text(0.015, 0.935, "Raw index. Blue: undervalued (cheap Big Mac). Red: overvalued. "
             "Price of a Big Mac in dollars in brackets.", fontsize=8.5, color=INK2)
    fig.text(0.015, 0.012, "Data: The Economist (big-mac-data, MIT licence) · github.com/Nassaux/big-mac-index",
             fontsize=7.5, color=INK2)
    plt.tight_layout(rect=(0, 0.02, 1, 0.92))
    out = out or ROOT / "images" / "big-mac-index-latest.png"
    fig.savefig(out, facecolor=fig.get_facecolor())
    plt.close(fig)
    return out


if __name__ == "__main__":
    print(make_chart())
