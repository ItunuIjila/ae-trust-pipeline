"""Dashboard. Run:  streamlit run app.py"""
import json
import sys
from pathlib import Path

import altair as alt
import duckdb
import streamlit as st

build_name = sys.argv[sys.argv.index("--build") + 1] if "--build" in sys.argv else "real"
build = Path(__file__).parent / "build" / build_name

st.set_page_config(page_title="A&E four-hour performance", layout="wide")
st.title("A&E four-hour performance: Hull and England")
if build_name != "real":
    st.warning(f"SIMULATED DATA for the '{build_name}' exercise. These are not real NHS figures.")

results_file = build / "run_results.json"
if not results_file.exists():
    st.error("No completed pipeline run found. Run `python run.py` first.")
    st.stop()
results = json.loads(results_file.read_text())["results"]
failed = [r for r in results if r["status"] in ("fail", "error")]
warned = [r for r in results if r["status"] == "warn"]
if failed:
    st.error("Figures withheld: the data did not pass its checks.")
    for r in failed:
        st.write(f"- {r['unique_id'].split('.')[2]}: {r.get('message')}")
    st.stop()


def query(sql: str):
    with duckdb.connect(str(build / "warehouse.duckdb"), read_only=True) as con:
        return con.execute(sql).df()


data = query("""
    select month, case org_code when 'RWA' then 'Hull trust (RWA)' else 'England' end as area,
           attendances, pct_within_4h, type1_pct_within_4h, source_file, provenance
    from ae_performance where org_code in ('RWA', 'ENGLAND') order by month
""")
measure = st.radio("Departments", ["All types", "Type 1 (major A&E) only"], horizontal=True)
column = "pct_within_4h" if measure == "All types" else "type1_pct_within_4h"

latest = data[data.month == data.month.max()]
for box, (_, row) in zip(st.columns(2), latest.iterrows()):
    box.metric(f"{row.area}, {row.month:%B %Y}", f"{row[column]:.1f}%")

st.altair_chart(
    alt.Chart(data).mark_line(point=True).encode(
        x=alt.X("month:T", title="Month"),
        y=alt.Y(f"{column}:Q", title="% within four hours", scale=alt.Scale(zero=False)),
        color=alt.Color("area:N", title=None),
        tooltip=["area", alt.Tooltip("month:T", format="%B %Y"), column, "source_file"],
    ), width="stretch")

st.header("Can I trust this?")
passed = sum(r["status"] == "pass" for r in results if r["unique_id"].startswith("test."))
a, b, c = st.columns(3)
a.metric("Checks passed", passed)
b.metric("Warnings", len(warned))
c.metric("Latest month", f"{data.month.max():%b %Y}")
for r in warned:
    st.warning(f"{r['unique_id'].split('.')[2]}: {r.get('message')}")

unconfirmed = query("select count(distinct source_file) as n from ae_performance "
                    "where provenance = 'third_party_copy'").n[0]
if unconfirmed:
    st.info(f"{unconfirmed} month(s) come from a third-party copy not yet confirmed against "
            "NHS England. Run `python -m pipeline.download`, then `python run.py`.")

st.subheader("Revisions")
revisions = query("select * from ae_revisions where org_code in ('RWA', 'ENGLAND') order by month")
if revisions.empty:
    st.write("No month has changed between stored versions.")
else:
    st.dataframe(revisions, hide_index=True)

st.subheader("Where each figure came from")
st.dataframe(data[["month", "area", "attendances", column, "source_file", "provenance"]],
             hide_index=True)
st.caption("Source: NHS England, A&E Attendances and Emergency Admissions. Contains public sector "
           "information licensed under the Open Government Licence v3.0.")
