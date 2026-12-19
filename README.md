<a className="gh-badge" href="https://datahub.io/core/bond-yields-gov-long-term"><img src="https://badgen.net/badge/icon/View%20on%20datahub.io/orange?icon=https://datahub.io/datahub-cube-badge-icon.svg&label&scale=1.25" alt="badge" /></a>

The 10-year US Treasury yield peaked above 15% in 1981, fell below 1% in 2020 and climbed back to around 5% by 2026; it was around 2.8% when the series starts in 1953. Monthly average yield from April 1953 to the latest month, from the Federal Reserve via FRED.

## What stands out

The yield peaked at 15.3% in September 1981 and hit its low of 0.6% in July 2020.

## Data

`data/us-10y.csv` has one row per month: `Date` (year and month) and `Yield` (percent). It is the Federal Reserve's monthly average of the daily 10-year constant-maturity yield (H.15), series RIFLGFCY10_N.M in the Fed's [Data Download Program](https://www.federalreserve.gov/datadownload/Choose.aspx?rel=H15) (the same numbers FRED publishes as [GS10](https://fred.stlouisfed.org/series/GS10)).

## Preparation

```bash
pip install -r scripts/requirements.txt
python scripts/process.py
```

The script fetches the whole series and rewrites the file. A GitHub Actions workflow runs it on the 1st of each month and commits only if the data gate passes.

## Source and licence

Source: Federal Reserve Board, [H.15 Selected Interest Rates](https://www.federalreserve.gov/releases/h15/). Licensed under the [Public Domain Dedication and License][pddl] (assuming either no rights or public domain license in source data).

[pddl]: http://opendatacommons.org/licenses/pddl/1.0/

