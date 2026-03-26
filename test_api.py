import argparse
import sys

import requests


DEFAULT_BASE_URL = "https://bigmac-api.onrender.com"
DEFAULT_TIMEOUT = 30


def build_url(base_url: str, path: str) -> str:
    return f"{base_url.rstrip('/')}{path}"


def get_json(base_url: str, path: str) -> tuple[int, object]:
    response = requests.get(build_url(base_url, path), timeout=DEFAULT_TIMEOUT)
    try:
        payload = response.json()
    except ValueError:
        payload = response.text
    return response.status_code, payload


def print_error(status_code: int, payload: object) -> int:
    print(f"Request failed with status {status_code}")
    print(payload)
    return 1


def print_entry(country: str, iso: str, currency_code: str, entry: dict) -> None:
    print(
        f"{country} ({iso}) on {entry.get('date', 'N/A')}: "
        f"{entry.get('local_price', 'N/A')} {currency_code}, "
        f"{entry.get('dollar_price', 'N/A')} USD"
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Query Big Mac price data for one country, optionally by year or exact date."
    )
    parser.add_argument(
        "iso",
        nargs="?",
        default="FRA",
    
        help="3-letter ISO country code, for example PRT or USA. Default: PRT.",
    )
    parser.add_argument(
        "--year",
        type=int,
        default=2024,
        help="Filter by year, for example 2024.",
    )
    parser.add_argument(
        "--date",
        help="Filter by exact date in YYYY-MM-DD format.",
    )
    parser.add_argument(
        "--base-url",
        default=DEFAULT_BASE_URL,
        help=f"API base URL. Default: {DEFAULT_BASE_URL}",
    )
    args = parser.parse_args()

    if args.year is not None and args.date:
        print("Use either --year or --date, not both.")
        return 1

    iso = args.iso.upper()

    if args.year is not None or args.date:
        status_code, payload = get_json(args.base_url, f"/history/{iso}")
        if status_code != 200:
            return print_error(status_code, payload)

        if not isinstance(payload, dict) or "history" not in payload:
            print("Unexpected response from /history endpoint")
            print(payload)
            return 1

        history = payload["history"]
        if args.date:
            matches = [entry for entry in history if entry.get("date") == args.date]
        else:
            matches = [
                entry for entry in history
                if entry.get("date", "").startswith(str(args.year))
            ]

        if not matches:
            print(f"No data found for {iso}.")
            return 1

        latest_status, latest_payload = get_json(args.base_url, f"/country/{iso}")
        currency_code = "N/A"
        if latest_status == 200 and isinstance(latest_payload, dict):
            currency_code = latest_payload.get("currency_code", "N/A")

        print(f"Found {len(matches)} matching record(s).")
        for entry in matches:
            print_entry(payload.get("country", iso), iso, currency_code, entry)
        return 0

    status_code, payload = get_json(args.base_url, f"/country/{iso}")
    if status_code != 200:
        return print_error(status_code, payload)

    if not isinstance(payload, dict):
        print("Unexpected response from /country endpoint")
        print(payload)
        return 1

    print_entry(
        payload.get("country", iso),
        payload.get("iso_a3", iso),
        payload.get("currency_code", "N/A"),
        payload,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
