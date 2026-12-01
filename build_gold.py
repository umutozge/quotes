import json, sys, requests, polars as pl
from datetime import date

OZ = 31.1034768  # grams per troy ounce
FROM = "2024-01-01"  # set to your first gold purchase date

r = requests.get(
    "https://api.frankfurter.dev/v2/rates",
    params={"base": "XAU", "quotes": "TRY", "from": FROM, "to": date.today().isoformat()},
    timeout=30,
)
r.raise_for_status()
rows = r.json()
if isinstance(rows, dict):
    rows = rows.get("rates", rows)

df = (
    pl.DataFrame(rows)
    .select(pl.col("date").cast(pl.Date), (pl.col("rate") / OZ).alias("close"))
    .sort("date")
)
if df.is_empty():
    sys.exit("no data returned")

out = df.with_columns(pl.col("date").dt.to_string("%Y-%m-%d"), pl.col("close").round(4))
with open("gram_altin_try.json", "w") as f:
    json.dump(out.to_dicts(), f)
