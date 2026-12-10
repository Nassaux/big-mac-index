# Big Mac Index API

A beginner-friendly FastAPI project that serves and analyzes Big Mac price data from a CSV file.

## Project Overview

This API lets you:
- Fetch the latest Big Mac price for a country
- View historical price data
- Get simple insights and trends
- Compare countries
- Search countries and currencies

## Project Structure

```text
Big Mac API/
|-- app/
|   |-- main.py
|   |-- data_loader.py
|   `-- transform.py
|-- data/
|   `-- big mac prices 2025.csv
|-- requirements.txt
|-- runtime.txt
|-- SECURITY.md
|-- test_api.py
`-- README.md
```

## Hosted API

The deployed API is available at:

`https://bigmac-api.onrender.com`

Useful hosted links:
- Root: `https://bigmac-api.onrender.com/`
- Swagger UI: `https://bigmac-api.onrender.com/docs`
- ReDoc: `https://bigmac-api.onrender.com/redoc`

Important:
- The hosted URL only works when the Render service is running and reachable.
- If the hosted service is sleeping, restarting, or Render is unavailable, the URL may be slow or temporarily fail.
- Your local server still works independently of that hosted deployment.

## Local Setup

### 1. Create a virtual environment

```bash
python -m venv .venv
```

### 2. Activate it

```bash
# Windows PowerShell
.\.venv\Scripts\Activate.ps1

# macOS/Linux
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

## Running Locally

Start the API from the project root:

```bash
python -m uvicorn app.main:app --reload --port 8001
```

Why this command:
- `app.main:app` runs the package correctly
- running `python app/main.py` can fail because of relative imports
- port `8001` avoids conflicts if `8000` is already in use

Local URLs:
- Root: `http://127.0.0.1:8001/`
- Swagger UI: `http://127.0.0.1:8001/docs`
- ReDoc: `http://127.0.0.1:8001/redoc`

## Simple API Test Script

The repo includes a small helper script for checking one country against the deployed API by default.

Default test:

```bash
python test_api.py
```

That defaults to:
- country: `FRA`
- year: `2024`
- base URL: `https://bigmac-api.onrender.com`

Examples:

```bash
python test_api.py PRT --year 2024
python test_api.py ESP --date 2024-07-01
python test_api.py USA
python test_api.py PRT --year 2024 --base-url http://127.0.0.1:8001
```

## Available Endpoints

### `GET /`

Returns basic API information and the available endpoint paths.

Example:

```bash
curl https://bigmac-api.onrender.com/
```

### `GET /country/{iso}`

Returns the latest available row for a country.

Example:

```bash
curl https://bigmac-api.onrender.com/country/USA
```

Example response:

```json
{
  "country": "United States",
  "iso_a3": "USA",
  "currency_code": "USD",
  "date": "2024-07-01",
  "local_price": 5.69,
  "dollar_price": 5.69,
  "dollar_ex": 1.0,
  "GDP_dollar": 77979.858
}
```

### `GET /history/{iso}`

Returns all historical rows for a country, plus derived metrics.

Example:

```bash
curl https://bigmac-api.onrender.com/history/PRT
```

### `GET /insight/{iso}`

Returns the latest insight summary for a country.

Example:

```bash
curl https://bigmac-api.onrender.com/insight/NOR
```

Example response:

```json
{
  "country": "Norway",
  "iso_a3": "NOR",
  "currency_code": "NOK",
  "date": "2024-07-01",
  "latest_price": 6.77,
  "price_change_pct": -5.18,
  "bm_gdp_ratio": 0.0000624,
  "rolling_avg_3": 6.8166666667,
  "trend": "Decreasing",
  "interpretation": "The Big Mac price is decreasing in Norway.",
  "key_factors": [
    "Strong year-over-year decrease"
  ],
  "explanation": "Latest price is 6.77 USD. Trend is decreasing."
}
```

### `GET /countries`

Lists all countries available in the dataset.

Example:

```bash
curl https://bigmac-api.onrender.com/countries
```

Note:
- The exact `total_countries` value can change when the dataset changes.

### `GET /search?term={text}`

Searches country names and currency codes.

Example:

```bash
curl "https://bigmac-api.onrender.com/search?term=port"
```

### `GET /compare/{iso1}/{iso2}`

Compares the latest available row for two countries.

Example:

```bash
curl https://bigmac-api.onrender.com/compare/PRT/ESP
```

### `GET /trend/{iso}?window={n}`

Returns rolling trend values for a country.

Example:

```bash
curl "https://bigmac-api.onrender.com/trend/NOR?window=3"
```

### `GET /alerts/{iso}`

Returns basic alert information for a country.

Example:

```bash
curl https://bigmac-api.onrender.com/alerts/NOR
```

### `GET /reload` (admin only)

Reloads the CSV into memory without restarting the app. Disabled unless the `RELOAD_TOKEN` environment variable is set; the request must send the same value in an `X-Admin-Token` header.

Example:

```bash
curl -H "X-Admin-Token: $RELOAD_TOKEN" http://127.0.0.1:8001/reload
```

## Configuration

| Variable | Purpose | Default |
|---|---|---|
| `ALLOWED_HOSTS` | Comma-separated hostnames accepted by the API | `*` (all) |
| `RELOAD_TOKEN` | Enables `/reload` and protects it | unset (reload disabled) |

Note:
- This is useful operationally, but it is not a substitute for updating the CSV file itself.

## Understanding the Metrics

### `price_change_pct`

Year-over-year percentage change in dollar price.

### `bm_gdp_ratio`

Big Mac price as a ratio of GDP per capita in dollars.

### `rolling_avg_3`

Three-period rolling average of dollar price.

### `trend`

Simple interpretation of the latest movement:
- `Increasing`: above 2%
- `Stable`: between -2% and 2%
- `Decreasing`: below -2%

## Troubleshooting

### `ModuleNotFoundError`

Install dependencies in your virtual environment:

```bash
pip install -r requirements.txt
```

### `ImportError: attempted relative import with no known parent package`

Run Uvicorn from the project root like this:

```bash
python -m uvicorn app.main:app --reload --port 8001
```

Do not run:

```bash
python app/main.py
```

### Port already in use

Use another port:

```bash
python -m uvicorn app.main:app --reload --port 8001
```

### Hosted URL is slow or unavailable

That means the deployed service may be sleeping, restarting, or temporarily unavailable. You can still run the API locally.

## Notes

- `runtime.txt` is for deployment platform Python version selection.
- `requirements.txt` defines the Python dependencies.
- `test_api.py` is only a simple checker; it is not a full automated test suite.
