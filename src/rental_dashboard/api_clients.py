from typing import Dict, List, Optional

import requests

from rental_dashboard.config import FRED_API_KEY, RENTCAST_API_KEY
from rental_dashboard.mock_data import mock_listings


def fetch_rentcast_listings(
    zip_code: str,
    limit: int = 50,
    api_key: Optional[str] = None,
) -> List[Dict]:
    rentcast_api_key = api_key or RENTCAST_API_KEY

    if not rentcast_api_key:
        print("RentCast API key not found. Using demo data.")
        return mock_listings(zip_code)

    url = "https://api.rentcast.io/v1/listings/rental/long-term"
    headers = {
        "X-Api-Key": rentcast_api_key,
        "accept": "application/json",
    }
    params = {
        "zipCode": zip_code,
        "status": "Active",
        "limit": limit,
    }

    try:
        resp = requests.get(url, headers=headers, params=params, timeout=10)
        resp.raise_for_status()
        return resp.json()
    except Exception as exc:
        print(f"RentCast API error: {exc}. Using demo data.")
        return mock_listings(zip_code)


def fetch_market_statistics(zip_code: str, api_key: Optional[str] = None) -> Optional[Dict]:
    rentcast_api_key = api_key or RENTCAST_API_KEY

    if not rentcast_api_key:
        return None

    url = "https://api.rentcast.io/v1/markets"
    headers = {
        "X-Api-Key": rentcast_api_key,
        "accept": "application/json",
    }
    params = {
        "zipCode": zip_code,
        "dataType": "All",
        "historyRange": 1,
    }

    try:
        resp = requests.get(url, headers=headers, params=params, timeout=10)
        resp.raise_for_status()
        return resp.json()
    except Exception:
        return None


def fetch_mortgage_rate() -> float:
    if not FRED_API_KEY:
        return 6.82

    url = "https://api.stlouisfed.org/fred/series/observations"
    params = {
        "series_id": "MORTGAGE30US",
        "api_key": FRED_API_KEY,
        "file_type": "json",
        "sort_order": "desc",
        "limit": 1,
    }

    try:
        resp = requests.get(url, params=params, timeout=8)
        resp.raise_for_status()
        data = resp.json()
        return float(data["observations"][0]["value"])
    except Exception:
        return 6.82
