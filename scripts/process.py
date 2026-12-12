"""Rebuild data/us-10y.csv from FRED's GS10 series.

GS10 is the Federal Reserve's monthly average of the 10-year US Treasury
constant-maturity yield (H.15), from April 1953. The whole series is fetched
and rewritten on every run, so revisions are picked up and nothing is appended
twice. A failed or malformed download raises, leaving the committed file as is.
"""
import csv
import io
import math
import os
import re

import requests

URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=GS10"
OUT = "data/us-10y.csv"


def main():
    response = requests.get(URL, timeout=60)
    response.raise_for_status()
    rows = list(csv.reader(io.StringIO(response.content.decode("utf-8"))))
    if not rows or rows[0][-1] != "GS10":
        raise ValueError(f"unexpected header from FRED: {rows[:1]}")

    data = []
    for date, value in rows[1:]:
        if not re.fullmatch(r"\d{4}-\d{2}-01", date):
            raise ValueError(f"unexpected date from FRED: {date!r}")
        # GS10 has no gaps; FRED's "." (missing), text, NaN or inf all stop the run
        if not math.isfinite(float(value)):
            raise ValueError(f"non-finite yield for {date}: {value!r}")
        data.append([date[:7], value])
    if len(data) < 800 or data[0][0] != "1953-04":
        raise ValueError(f"only {len(data)} months from FRED, starting {data[:1]}")
    for (a, _), (b, _) in zip(data, data[1:]):
        y, m = map(int, a.split("-"))
        expected = f"{y + m // 12}-{m % 12 + 1:02d}"
        if b != expected:
            raise ValueError(f"months not consecutive: {a} then {b}")

    with open(OUT, newline="") as f:
        previous = sum(1 for _ in f) - 1
    if len(data) < previous:
        raise ValueError(f"FRED returned {len(data)} months, fewer than the {previous} already published")

    tmp = OUT + ".tmp"
    with open(tmp, "w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["Date", "Yield"])
        writer.writerows(data)
    os.replace(tmp, OUT)  # never leave a half-written file
    print(f"wrote {len(data)} months to {OUT}, {data[0][0]} to {data[-1][0]}")


if __name__ == "__main__":
    main()
