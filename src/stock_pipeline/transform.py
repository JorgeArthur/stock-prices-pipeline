from decimal import Decimal
from datetime import date

def transform_daily(raw_data):
    metadata = raw_data["Meta Data"]
    symbol = metadata["2. Symbol"]
    time_series = raw_data["Time Series (Daily)"]

    records = []

    for trade_date, values in time_series.items():
        trade_date = date.fromisoformat(trade_date)
        record = {
            "symbol": symbol,
            "trade_date": trade_date,
            "open": Decimal(values["1. open"]),
            "high": Decimal(values["2. high"]),
            "low": Decimal(values["3. low"]),
            "close": Decimal(values["4. close"]),
            "volume": int(values["5. volume"])
        }
        records.append(record)
    return records