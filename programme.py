from pathlib import Path

import pandas as pd


def programme_flag(country, proxy, path=Path("data/imf_arrangements.csv")):
    """Count any overlap with a calendar year, including both endpoints."""
    if path.exists():
        history = pd.read_csv(path, parse_dates=["approval_date", "expiry_date"])
        records = history.loc[history.country == country]
        if not records.empty:
            active = pd.Series(False, index=proxy.index)
            for row in records.itertuples():
                active |= proxy.index.to_series().between(row.approval_date.year,
                                                         row.expiry_date.year)
            return active, "IMF arrangement in force"
    return proxy, "Fallback proxy (IMF credit rose)"
