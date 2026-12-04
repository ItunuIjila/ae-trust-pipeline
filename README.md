# From Dataset to Dashboard: a trustworthy reporting pipeline with open source

Turn NHS England's monthly A&E files into a dashboard that can answer: where did this number come from, has it been checked, and has it changed?

Steps for this pipeline: 

    NHS CSV files ->  raw copies -> DuckDB -> dbt models and tests -> Streamlit

## Quick start 

**Using Gitub codespaces** 
Fork this repo on Github 
choose Code, then Codespaces, then Create codespace. It installs and builds for you. 
run 'python run.py'
Then run `streamlit run app.py`.

## Put it online on Streamlit

1. Publish this repository on GitHub as a public repository.
2. Go to share.streamlit.io and sign in with GitHub.
3. Choose **Create app**, pick the repository and branch, and set the main file to `app.py`.
4. Under **Advanced settings**, choose Python 3.12, then **Deploy**.

## Using Google Collab 

Access the code here: 

https://colab.research.google.com/drive/1EV6vQ2V39NHFLO8BRRW664QYUtncRvJe#scrollTo=8338b89d


## using your computer : 


You need Python 3.10 to 3.13 and Git.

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




Note:  A free app on streamlit goes to sleep when nobody has visited for a while, so open it a few minutes before you need it.



## To Get the latest Data for the pipeline 

    python -m pipeline.download
    python run.py

The downloader never overwrites a file. A republished month is saved alongside the old one and appears under "Revisions".

## What makes this pipeline trustworthy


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
* See [DATA.md](DATA.md) for where the bundled snapshot came from 



Data source: https://www.england.nhs.uk/statistics/statistical-work-areas/
You can view the dashboard here: https://ae-trust-pipeline-pydata-hull.streamlit.app/

Codespace link: https://special-broccoli-xq5xxpj5prpcxqv-8501.app.github.dev/

Workshop exercises are in [WORKSHOP.md](WORKSHOP.md).


## Slides

https://docs.google.com/presentation/d/1Em7fXRxLXnEzWTwc7TXRo60buQL6RvV81RuplnRloag/edit?usp=sharing