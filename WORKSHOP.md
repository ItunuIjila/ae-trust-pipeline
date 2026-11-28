# Exercises: break it on purpose

Each command works on a copy of the data in `build/`. The real files are never touched. Predict what will happen before you run it.

| # | Run | Then look at | Discuss |
|---|---|---|---|
| 1 | `python run.py` | `streamlit run app.py` | Which file did the latest Hull figure come from? |
| 2 | `python run.py --scenario tampered` | The STOP message | Who could edit a spreadsheet in your organisation without anyone knowing? |
| 3 | `python run.py --scenario duplicate` | The failed test name | The totals still add up. Why was that not enough? |
| 4 | `python run.py --scenario negative` | `dbt/tests/no_negative_counts.sql` | What other impossible values should be tested? |
| 5 | `python run.py --scenario missing-month` | The dashboard: `streamlit run app.py -- --build missing-month` | Is withholding the figures better than showing a gap? |
| 6 | `python run.py --scenario revision` | `streamlit run app.py -- --build revision`, "Revisions" | Every check passes, yet a number changed. Who needs to be told? |

## Stretch task

Add a test that fails if any provider reports more 12 hour waits than emergency admissions via A&E. Create a `.sql` file in `dbt/tests/` that returns the offending rows, then run `python run.py`. Investigate before assuming the data is wrong: the two measures may not count the same patients.
