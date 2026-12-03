# From Dataset to Dashboard: a trustworthy reporting pipeline with open source

Turn NHS England's monthly A&E files into a dashboard that can answer: where did this number come from, has it been checked, and has it changed?

    NHS CSV files ->  raw copies -> DuckDB -> dbt models and tests -> Streamlit

## Quick start

You need Python 3.10 to 3.13 and Git. A snapshot of the data is included, so only the install needs the internet.

**1. Get the code** (or use "Download ZIP" and unzip it), then open a terminal in the folder.

**2. Create an environment and install**

macOS or Linux:

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt

Windows (PowerShell):

    py -m venv .venv
    .venv\Scripts\Activate.ps1
    pip install -r requirements.txt

**3. Build and test the data**

    python run.py

You should see `All checks passed.`

**4. Open the dashboard**

    streamlit run app.py

**No local Python?** Once this repo is on GitHub, choose Code, then Codespaces, then Create codespace. It installs and builds for you. Then run `streamlit run app.py`.

## Put it online (Streamlit Community Cloud)

1. Publish this repository on GitHub as a public repository.
2. Go to share.streamlit.io and sign in with GitHub.
3. Choose **Create app**, pick the repository and branch, and set the main file to `app.py`.
4. Under **Advanced settings**, choose Python 3.12, then **Deploy**.

The first visitor triggers a build of the data and checks, which takes under a minute. Later visitors get the saved result. A free app goes to sleep when nobody has visited for a while, so open it a few minutes before you need it.

## The dashboard pages

* **Overview:** a plain-English headline, change since last month, and the trend chart.
* **Can I trust this?:** checks passed, warnings, revisions and where each figure came from.
* **About the data:** method, source, licence and limits.

## Get the latest official data

    python -m pipeline.download
    python run.py

The downloader never overwrites a file. A republished month is saved alongside the old one and appears under "Revisions".

## What makes it trustworthy

| Question | How it is answered | Where |
|---|---|---|
| Has a raw file been edited? | SHA-256 fingerprint checked on every load | `pipeline/load.py` |
| Has the file layout changed? | Exact column check | `pipeline/common.py` |
| Do the rows add up? | Compared with the TOTAL row in each file | `dbt/tests/` |
| Duplicates, negatives, gaps, Hull missing? | One dbt test each | `dbt/tests/` |
| Do we match the published headline? | September 2026 comparison (warning) | `dbt/seeds/` |
| Did a month change? | Every version kept and compared | `dbt/models/marts/ae_revisions.sql` |
| What if a check fails? | The dashboard withholds the figures | `app.py` |

## How the main figure is calculated

`(all attendances - attendances over 4 hours) / all attendances`, covering every department type including booked appointments. Percentages are calculated from summed counts, never averaged. "Hull trust" is organisation code `RWA` and covers the whole trust's A&E returns, not one building.

## Limits

* The checks show the data is consistent, not that hospitals recorded it correctly.
* See [DATA.md](DATA.md) for where the bundled snapshot came from and what is still unconfirmed.

## Explore further

    dbt docs generate --project-dir dbt --profiles-dir dbt --target-path ../build/real
    dbt docs serve --project-dir dbt --profiles-dir dbt --target-path ../build/real

(Set `AE_DB` to the full path of `build/real/warehouse.duckdb` first.) This shows the lineage graph.

Data source: https://www.england.nhs.uk/statistics/statistical-work-areas/
You can view the dashboard here: https://ae-trust-pipeline-pydata-hull.streamlit.app/

Codespace link: https://special-broccoli-xq5xxpj5prpcxqv-8501.app.github.dev/

Workshop exercises are in [WORKSHOP.md](WORKSHOP.md).
