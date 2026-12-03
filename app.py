"""Dashboard. Run:  streamlit run app.py"""
import json
import sys
from pathlib import Path

import altair as alt
import duckdb
import pandas as pd
import streamlit as st

ROOT = Path(__file__).parent
build_name = sys.argv[sys.argv.index("--build") + 1] if "--build" in sys.argv else "real"
BUILD = ROOT / "build" / build_name
SIMULATED = build_name != "real"

LIMITS = [
    "The checks show the data is consistent, not that hospitals recorded it correctly.",
    "The latest month can be revised by NHS England later. The Revisions table on the "
    "'Can I trust this?' page shows any change we have stored.",
    "'Hull trust' is the whole trust's A&E return (organisation code RWA), not one building.",
    "'All types' includes minor injury and urgent treatment centres, so it is higher than "
    "'Type 1', which counts only major A&E departments.",
    "This shows how quickly patients were dealt with, not the quality of their care.",
]

# One colour and one line style per series, used in every chart so they read the same way.
SERIES = ["England", "Hull trust", "95% standard"]
COLOURS = ["#2B7BBA", "#E8710A", "#7A8B94"]
DASHES = [[1, 0], [6, 4], [2, 3]]

st.set_page_config(page_title="A&E four-hour performance", layout="wide")


@st.cache_resource(show_spinner=False)
def ensure_built() -> bool:
    """On a fresh server there is no build folder yet, so make one (first visitor only)."""
    if not SIMULATED and not (BUILD / "run_results.json").exists():
        from pipeline.build import build
        build()
    return True


with st.spinner("First visit: building the data and running the checks. This takes under a minute."):
    ensure_built()

results_file = BUILD / "run_results.json"
if not results_file.exists():
    st.error("No completed pipeline run found. Run `python run.py` first.")
    st.stop()
results = json.loads(results_file.read_text())["results"]
tests = [r for r in results if r["unique_id"].startswith("test.")]
failed = [r for r in results if r["status"] in ("fail", "error")]
warned = [r for r in results if r["status"] == "warn"]


def name_of(result: dict) -> str:
    return result["unique_id"].split(".")[2]


def query(sql: str):
    with duckdb.connect(str(BUILD / "warehouse.duckdb"), read_only=True) as con:
        return con.execute(sql).df()


def banner() -> None:
    if SIMULATED:
        st.warning(f"SIMULATED DATA for the '{build_name}' exercise. These are not real NHS figures.")


def footer(latest) -> None:
    st.divider()
    st.caption(f"Data up to {latest:%B %Y}. Source: NHS England, A&E Attendances and Emergency "
               "Admissions. Contains public sector information licensed under the Open "
               "Government Licence v3.0.")


def show_limits() -> None:
    for line in LIMITS:
        st.markdown(f"- {line}")


def month_view(column: str, scope: str, months: list) -> None:
    """Pick one month and see every trust's result, with Hull, England and the standard marked."""
    st.divider()
    st.subheader("Look at one month")
    st.write("Pick a month to see how every trust with a major A&E did, and where Hull sits.")
    picked = st.select_slider("Month", options=months, value=months[-1],
                              format_func=lambda m: f"{m:%B %Y}")
    month_data = query("select org_code, type1_attendances, pct_within_4h, type1_pct_within_4h "
                       f"from ae_performance where month = '{picked:%Y-%m-%d}'")
    hull_row = month_data.loc[month_data.org_code == "RWA", column]
    england_row = month_data.loc[month_data.org_code == "ENGLAND", column]
    if hull_row.empty or pd.isna(hull_row.iloc[0]) or england_row.empty:
        st.info(f"No {scope} figure is available for Hull's trust in {picked:%B %Y}.")
        return
    hull, england = float(hull_row.iloc[0]), float(england_row.iloc[0])
    # Compare like with like: only trusts that run a major (Type 1) A&E, as NHS England does.
    # Small urgent-care providers with no major A&E would otherwise fill the top of the chart.
    trusts = month_data[(month_data.org_code != "ENGLAND")
                        & (month_data.type1_attendances > 0)].dropna(subset=[column])
    total = len(trusts)
    rank = int((trusts[column] > hull).sum()) + 1
    met = int((trusts[column] >= 95).sum())

    for box, (label, text, help_text) in zip(st.columns(3), [
            (f"Hull trust, {picked:%B %Y}", f"{hull:.1f}%", None),
            (f"England, {picked:%B %Y}", f"{england:.1f}%", None),
            ("Hull's rank among trusts", f"{rank} of {total}",
             "Out of trusts with a major (Type 1) A&E. 1 is the best-performing trust.")]):
        box.metric(label, text, help=help_text)

    marks = pd.DataFrame({"label": SERIES, "value": [england, hull, 95.0]})
    scale = alt.Scale(domain=[0, 100])
    bars = alt.Chart(trusts).mark_bar(color="#B8C7CF").encode(
        x=alt.X(f"{column}:Q", bin=alt.Bin(step=5, extent=[0, 100]), scale=scale,
                title="% within four hours"),
        y=alt.Y("count():Q", title="Number of trusts"))
    lines = alt.Chart(marks).mark_rule(size=3).encode(
        x=alt.X("value:Q", scale=scale),
        color=alt.Color("label:N", title=None, scale=alt.Scale(domain=SERIES, range=COLOURS)),
        strokeDash=alt.StrokeDash("label:N", legend=None,
                                  scale=alt.Scale(domain=SERIES, range=DASHES)),
        tooltip=["label", alt.Tooltip("value:Q", format=".1f")])
    st.altair_chart(alt.layer(bars, lines), width="stretch")
    reached = "No trust reached" if met == 0 else f"{met} trust(s) reached"
    st.caption(f"Chart summary, {picked:%B %Y}: {total} trusts with a major A&E, grouped in steps of five points. "
               f"Results ranged from {trusts[column].min():.1f}% to {trusts[column].max():.1f}%, "
               f"with a middle value of {trusts[column].median():.1f}%. Hull's trust was at "
               f"{hull:.1f}% and England at {england:.1f}%. {reached} the 95% standard. "
               "The lines differ in style as well as colour.")


def overview() -> None:
    banner()
    st.title("A&E four-hour performance: Hull and England")
    if failed:
        st.error("Figures withheld: the data did not pass its checks. "
                 "See 'Can I trust this?' for details.")
        st.stop()
    data = query("""
        select month,
               case org_code when 'RWA' then 'Hull trust' else 'England' end as area,
               pct_within_4h, type1_pct_within_4h
        from ae_performance where org_code in ('RWA', 'ENGLAND') order by month""")
    choice = st.radio("Which departments?", ["All types", "Type 1 (major A&E) only"],
                      horizontal=True,
                      help="Type 1 means major, consultant-led A&E departments. "
                           "All types also includes urgent treatment and minor injury units.")
    column = "pct_within_4h" if choice == "All types" else "type1_pct_within_4h"
    scope = "attendances" if choice == "All types" else "major (Type 1) A&E attendances"

    months = sorted(data.month.unique())
    now, before = months[-1], months[-2]
    value = {(r.area, r.month): r[column] for _, r in data.iterrows()}
    hull, england = value["Hull trust", now], value["England", now]
    gap = round(hull - england, 1)
    position = ("level with" if gap == 0 else
                f"{abs(gap):.1f} percentage points {'above' if gap > 0 else 'below'}")
    st.subheader(f"In {now:%B %Y}, {hull:.1f}% of {scope} at Hull's trust were dealt with "
                 f"within four hours, {position} England ({england:.1f}%).")

    for box, area in zip(st.columns(2), ["Hull trust", "England"]):
        change = value[area, now] - value[area, before]
        box.metric(f"{area}, {now:%B %Y}", f"{value[area, now]:.1f}%",
                   delta=f"{change:+.1f} points since {before:%B}")

    st.altair_chart(
        alt.Chart(data).mark_line(point=True).encode(
            x=alt.X("month:T", title="Month",
                    axis=alt.Axis(format="%b %y", tickCount="month", labelAngle=-45)),
            y=alt.Y(f"{column}:Q", title="% within four hours", scale=alt.Scale(zero=False)),
            color=alt.Color("area:N", title=None,
                            scale=alt.Scale(domain=SERIES[:2], range=COLOURS[:2])),
            strokeDash=alt.StrokeDash("area:N", title=None,
                                      scale=alt.Scale(domain=SERIES[:2], range=DASHES[:2])),
            tooltip=["area", alt.Tooltip("month:T", format="%B %Y"), column],
        ), width="stretch")
    spans = []
    for area in ["Hull trust", "England"]:
        series = data[data.area == area][column]
        spans.append(f"{area} ranged from {series.min():.1f}% to {series.max():.1f}%")
    st.caption(f"Chart summary, {len(months)} months from {months[0]:%B %Y}: "
               + " and ".join(spans) + ". The two lines differ in style as well as colour.")

    month_view(column, scope, months)

    with st.expander("What these figures cannot tell you"):
        show_limits()
    st.page_link(trust_page, label="Can I trust this? See the checks and revisions")
    footer(now)


def trust() -> None:
    banner()
    st.title("Can I trust this?")
    a, b, c = st.columns(3)
    a.metric("Checks passed", sum(r["status"] == "pass" for r in tests))
    b.metric("Warnings", len(warned))
    c.metric("Checks failed", len(failed))
    if failed:
        st.error("Figures are withheld on the Overview page until these are fixed.")
    elif warned:
        st.warning("Everything passed except the warnings below.")
    else:
        st.success("Every check passed.")
    for r in failed + warned:
        st.write(f"**{name_of(r)}** ({r['status']}): {r.get('message')}")
    with st.expander("All checks"):
        st.dataframe([{"check": name_of(r), "result": r["status"]} for r in tests],
                     hide_index=True)

    unconfirmed = query("select count(distinct source_file) as n from ae_performance "
                        "where provenance = 'third_party_copy'").n[0]
    if unconfirmed:
        st.info(f"{unconfirmed} month(s) come from a third-party copy not yet confirmed against "
                "NHS England. Run `python -m pipeline.download`, then `python run.py`.")

    st.subheader("Revisions")
    revisions = query("select * from ae_revisions where org_code in ('RWA', 'ENGLAND') "
                      "order by month")
    if revisions.empty:
        st.write("No month has changed between stored versions.")
    else:
        st.dataframe(revisions, hide_index=True)

    st.subheader("Where each figure came from")
    st.dataframe(query("""
        select month, case org_code when 'RWA' then 'Hull trust' else 'England' end as area,
               attendances, pct_within_4h, type1_pct_within_4h, source_file, provenance
        from ae_performance where org_code in ('RWA', 'ENGLAND') order by month desc, area"""),
        hide_index=True)
    footer(query("select max(month) as m from ae_performance").m[0])


def about() -> None:
    banner()
    st.title("About the data")
    st.markdown(
        "**Source:** NHS England's monthly A&E Attendances and Emergency Admissions statistics, "
        "one row per provider per month.\n\n"
        "**The main figure** is (all attendances minus attendances over four hours) divided by "
        "all attendances. It is calculated from summed counts, never by averaging percentages.\n\n"
        "**Where the files are kept:** every file is fingerprinted when stored, and a republished "
        "month is saved beside the old version instead of replacing it.")
    st.subheader("What these figures cannot tell you")
    show_limits()
    footer(query("select max(month) as m from ae_performance").m[0])


overview_page = st.Page(overview, title="Overview", icon=":material/dashboard:", default=True)
trust_page = st.Page(trust, title="Can I trust this?", icon=":material/verified:", url_path="trust")
about_page = st.Page(about, title="About the data", icon=":material/info:", url_path="about")
st.navigation([overview_page, trust_page, about_page]).run()