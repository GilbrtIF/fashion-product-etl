import re
from decimal import Decimal
import pandas as pd
from .errors import checked

EXCHANGE_RATE = 16000
FIELDS = ["Title", "Price", "Rating", "Colors", "Size", "Gender"]


@checked
def _convert_price_to_rupiah(price):
    match = re.fullmatch(r"\$\s*(\d+(?:\.\d{1,2})?)", str(price).strip())
    if match and Decimal(match[1]) > 0:
        return float(Decimal(match[1]) * EXCHANGE_RATE)
    return None


@checked
def _clean_rating(rating):
    match = re.fullmatch(r"(\d+(?:\.\d+)?)\s*/\s*5", str(rating).strip())
    if match and 0 <= float(match[1]) <= 5:
        return float(match[1])
    return None


@checked
def transform_data(data):
    raw = pd.DataFrame(data)
    columns = FIELDS + (["timestamp"] if "timestamp" in raw else [])
    df = raw.reindex(columns=columns).copy()
    for col in ("Title", "Size", "Gender"):
        values = df[col].astype("string").str.strip()
        if col != "Title":
            values = values.str.removeprefix(col + ":").str.strip()
        df[col] = values.mask(values.str.lower().isin(
            ["", "unknown product", "none", "nan", "null", "n/a"]
        )).astype(object)
    df["Price"] = df.Price.map(_convert_price_to_rupiah).astype(float)
    df["Rating"] = df.Rating.map(_clean_rating).astype(float)
    colors = df.Colors.astype("string").str.extract(r"^([1-9]\d*)\s+Colors?$", expand=False)
    df["Colors"] = pd.to_numeric(colors, errors="coerce")
    if "timestamp" in df:
        times = pd.to_datetime(df.timestamp, utc=True, errors="coerce", format="ISO8601")
        df["timestamp"] = times.dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    df = df.dropna().drop_duplicates(subset=FIELDS).reset_index(drop=True)
    df["Colors"] = df.Colors.astype(int)
    return df
