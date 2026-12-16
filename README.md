# How much should your Big Mac cost? 🍔

The **Big Mac index**, created by *The Economist* in 1986, compares the price of a Big Mac around the world to judge whether currencies look cheap or expensive. If exchange rates were "fair", a burger would cost the same everywhere. It doesn't, and the gap tells a story.

This project serves that index in three ways, all from the same data:

| | What it is | Link |
|---|---|---|
| 🌍 **Live page** | Interactive map and ranking: pick your country, compare against the dollar or the euro | [nassaux.github.io/big-mac-index](https://nassaux.github.io/big-mac-index/) |
| ⚙️ **API** | FastAPI service: prices, history, trends, and the index itself | [bigmac-api.onrender.com/docs](https://bigmac-api.onrender.com/docs) |
| 📊 **Tableau dashboard** | Prices by country in USD and local currency | [Tableau Public](https://public.tableau.com/app/profile/antoine.nassaux/viz/TheBigMacIndex2025/Dashboard12) |

![Big Mac index vs the US dollar, latest release](images/big-mac-index-latest.png)

## What the burger says (July 2026)

- 💸 **Most expensive Big Macs:** Switzerland ($9.04), Uruguay ($8.94), Norway ($8.05). Against the dollar, the Swiss franc looks 45% overvalued.
- 🍔 **Cheapest:** Indonesia ($2.38), Taiwan ($2.42), India ($2.45). They were already the three cheapest in January 2025.
- 🇦🇷 **Argentina dropped out of the top 3.** Its Big Mac cost $6.95 in January 2025 (20% overvalued against the dollar). By July 2026 it's $5.91 and 5% undervalued.
- 🇪🇺 **The euro went from fair to expensive.** It was roughly at parity with the dollar in burger terms in January 2025 (+3%); by July 2026 it's 14% overvalued. In Spain a Big Mac now costs $6.75 vs $6.22 in the US.
- 📈 **Burgerflation:** a Big Mac cost $2.24 in the US in 2000. It's $6.22 now.

These are lighthearted signals, not trading advice: one burger isn't a cost-of-living survey, and taxes, rents and local competition all move the price.

## How the index is calculated

- **Raw index:** convert each country's Big Mac price into dollars (or euros) at the market exchange rate and compare it with the price in the US (or euro area). -30% means the burger is 30% cheaper, so the currency looks 30% undervalued.
- **GDP-adjusted index:** burgers are cheaper in poorer countries partly because labour costs less. For each release, a regression of dollar prices on GDP per person gives the price you'd *expect* for each country's income level, and each currency is judged against that.

Both follow The Economist's published method, implemented in [`app/valuation.py`](app/valuation.py). **The results match The Economist's own published index to 5 decimal places**, and [`tests/test_valuation.py`](tests/test_valuation.py) checks this on every run. Base currencies available: USD, EUR, GBP, JPY, CNY.

## The API

Hosted at `https://bigmac-api.onrender.com` (free tier: the first call after a quiet period can take ~30 seconds while it wakes up). Interactive docs at [`/docs`](https://bigmac-api.onrender.com/docs).

| Endpoint | Returns |
|---|---|
| `GET /valuation/{iso}?base=USD` | **New.** Raw and GDP-adjusted index for a country, a plain-English verdict, and its history |
| `GET /ranking?base=EUR&adjusted=false&order=under&limit=10` | **New.** Most under- or overvalued currencies at the latest release |
| `GET /country/{iso}` | Latest price, exchange rate and GDP for a country |
| `GET /history/{iso}` | Full price history with derived metrics |
| `GET /insight/{iso}` | Year-over-year change, trend and a short interpretation |
| `GET /compare/{iso1}/{iso2}` | Two countries side by side |
| `GET /trend/{iso}?window=3` | Rolling trend of the dollar price |
| `GET /alerts/{iso}` | Large price moves and volatility flags |
| `GET /countries`, `GET /search?term=` | Country list and search |

```bash
curl "https://bigmac-api.onrender.com/valuation/ESP?base=USD"
```

```json
{
  "country": "Spain",
  "currency_code": "EUR",
  "base": "USD",
  "date": "2026-07-01",
  "dollar_price": 6.7476,
  "raw_index": 0.0848,
  "gdp_adjusted_index": 0.2645,
  "verdict": "8% overvalued against the USD",
  "verdict_gdp_adjusted": "26% overvalued against the USD",
  "history": ["..."]
}
```

Security: input validation, rate limiting, security headers, trusted hosts, and a token-protected `/reload`. Details in [SECURITY.md](SECURITY.md).

## Keeping it fresh

The Economist publishes new prices twice a year (January and July). **The refresh is automatic:** a scheduled GitHub Actions job ([`refresh-data.yml`](.github/workflows/refresh-data.yml)) checks for a new release every month. When there is one, it rebuilds everything, runs the tests and opens a pull request for review.

To refresh by hand:

```bash
python scripts/update_data.py   # download, recompute, rebuild the page
python scripts/make_chart.py    # redraw the README chart
```

It downloads their latest source data, recomputes the index, and rebuilds:

- `data/big-mac-source-data.csv`: the data the API serves
- `data/big-mac-index.csv`: raw and GDP-adjusted index for five base currencies
- `data/tableau/big-mac-tableau.csv`: one tidy file for the Tableau dashboard
- `docs/index.html`: the live page
- `images/big-mac-index-latest.png`: the chart at the top of this README

## Run it locally

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8001  # then open http://127.0.0.1:8001/docs

pip install -r requirements-dev.txt
python -m pytest -q                                  # API and methodology tests
python test_api.py ESP --base-url http://127.0.0.1:8001   # quick manual check
```

## Project structure

```text
├── app/
│   ├── main.py            # FastAPI app and endpoints
│   ├── data_loader.py     # loads the source CSV
│   ├── transform.py       # YoY change, rolling averages, trends, alerts
│   └── valuation.py       # the Big Mac index (raw and GDP-adjusted)
├── scripts/
│   ├── update_data.py     # download, recompute, export
│   ├── build_site.py      # builds the live page
│   └── make_chart.py      # README chart
├── .github/workflows/     # monthly check for new data, opens a pull request
├── data/                  # source data, computed index, Tableau export
├── docs/                  # live page (GitHub Pages)
├── tests/                 # API tests and a check against The Economist's figures
└── images/                # README charts and the Tableau dashboard
```

## Tableau version

The first version of this project was a Tableau dashboard of January 2025 prices, in USD and local currency.

![Tableau dashboard: The Big Mac Index 2025](images/tableau-big-mac-index-2025.png)

## Credits

Data: [The Economist, big-mac-data](https://github.com/TheEconomist/big-mac-data) (MIT licence). This project is not affiliated with The Economist or McDonald's.

**Tools:** Python (pandas, NumPy), FastAPI, Render, Plotly.js, GitHub Pages, GitHub Actions, Tableau
