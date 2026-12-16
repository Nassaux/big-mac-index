"""API tests: run with `python -m pytest -q`."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_root_lists_new_endpoints():
    body = client.get("/").json()
    assert "valuation" in body["endpoints"] and "ranking" in body["endpoints"]


def test_country_latest_release():
    body = client.get("/country/USA").json()
    assert body["iso_a3"] == "USA" and body["date"] >= "2026-01-01"


def test_valuation_base_country_is_zero():
    body = client.get("/valuation/USA?base=USD").json()
    assert body["raw_index"] == 0 and body["gdp_adjusted_index"] == 0


def test_valuation_rejects_unknown_base():
    assert client.get("/valuation/FRA?base=XYZ").status_code == 400


def test_ranking_is_sorted():
    under = client.get("/ranking?base=EUR&limit=5").json()["results"]
    values = [r["index"] for r in under]
    assert values == sorted(values) and len(values) == 5
    over = client.get("/ranking?base=EUR&limit=5&order=over").json()["results"]
    assert over[0]["index"] >= over[-1]["index"]


def test_unknown_country_404():
    assert client.get("/valuation/ZZZ").status_code == 404
