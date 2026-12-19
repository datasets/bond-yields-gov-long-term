"""Rebuild data/us-10y.csv from the Federal Reserve's H.15 monthly 10-year yield.

Series H15/H15/RIFLGFCY10_N.M from the Fed's Data Download Program: the monthly
average of the 10-year US Treasury constant-maturity yield, from April 1953
(the same numbers FRED publishes as GS10; FRED's CSV now refuses scripts). The whole series is fetched
and rewritten on every run, so revisions are picked up and nothing is appended
twice. A failed or malformed download raises, leaving the committed file as is.
"""
import csv
import io
import math
import os
import re

import requests

URL = (
    "https://www.federalreserve.gov/datadownload/Output.aspx?rel=H15"
    "&series=0809abf197c17f1ff0b2180fe7015cc3&lastobs=&from=&to="
    "&filetype=csv&label=include&layout=seriescolumn"
)
SERIES = "RIFLGFCY10_N.M"
HEADERS = {"User-Agent": "datahub-commons-refresh/1.0 (+https://github.com/datasets; hello@datahub.io)"}
OUT = "data/us-10y.csv"


def main():
    response = requests.get(URL, headers=HEADERS, timeout=60)
    response.raise_for_status()
    rows = list(csv.reader(io.StringIO(response.content.decode("utf-8-sig"))))
    # Five label rows, then the "Time Period" header row
    if len(rows) < 7 or rows[5] != ["Time Period", SERIES]:
        raise ValueError(f"unexpected header from the Fed: {rows[5:6]}")

    data = []
    for date, value in rows[6:]:
        if not re.fullmatch(r"\d{4}-\d{2}", date):
            raise ValueError(f"unexpected date from the Fed: {date!r}")
        # The series has no gaps; "ND" (no data), text, NaN or inf all stop the run
        if not math.isfinite(float(value)):
            raise ValueError(f"non-finite yield for {date}: {value!r}")
        data.append([date, value])
    if len(data) < 800 or data[0][0] != "1953-04":
        raise ValueError(f"only {len(data)} months from the Fed, starting {data[:1]}")
    for (a, _), (b, _) in zip(data, data[1:]):
        y, m = map(int, a.split("-"))
        expected = f"{y + m // 12}-{m % 12 + 1:02d}"
        if b != expected:
            raise ValueError(f"months not consecutive: {a} then {b}")

    with open(OUT, newline="") as f:
        previous = sum(1 for _ in f) - 1
    if len(data) < previous:
        raise ValueError(f"the Fed returned {len(data)} months, fewer than the {previous} already published")

    tmp = OUT + ".tmp"
    with open(tmp, "w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["Date", "Yield"])
        writer.writerows(data)
    os.replace(tmp, OUT)  # never leave a half-written file
    print(f"wrote {len(data)} months to {OUT}, {data[0][0]} to {data[-1][0]}")


if __name__ == "__main__":
    main()
