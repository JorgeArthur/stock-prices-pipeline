import requests
import os
from dotenv import load_dotenv

def fetch_daily(session, symbol, api_key):
    params = {
        "function": "TIME_SERIES_DAILY",
        "symbol": symbol,
        "apikey": api_key
    }

    url = "https://www.alphavantage.co/query"

    response = session.get(
        url,
        params=params,
        timeout=30
    )
    response.raise_for_status()
    data = response.json()
    if "Error Message" in data:
        raise ValueError(data["Error Message"])

    if "Note" in data:
        raise RuntimeError(data["Note"])

    if "Information" in data:
        raise RuntimeError(data["Information"])
    return data