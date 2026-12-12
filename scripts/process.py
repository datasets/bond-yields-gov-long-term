"""Rebuild data/us-10y.csv from FRED's GS10 series.

GS10 is the Federal Reserve's monthly average of the 10-year US Treasury
constant-maturity yield (H.15), from April 1953. The whole series is fetched
and rewritten on every run, so revisions are picked up and nothing is appended
twice. A failed or malformed download raises, leaving the committed file as is.
"""
import csv
import io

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
        if value in ("", "."):  # FRED marks a missing month with "."
            continue
        data.append([date[:7], value])
    if len(data) < 800:
        raise ValueError(f"only {len(data)} months from FRED")

    with open(OUT, "w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["Date", "Yield"])
        writer.writerows(data)
    print(f"wrote {len(data)} months to {OUT}, {data[0][0]} to {data[-1][0]}")


if __name__ == "__main__":
    main()
