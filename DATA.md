# Data

**Publisher:** NHS England, A&E Attendances and Emergency Admissions (monthly provider-level CSV files).
https://www.england.nhs.uk/statistics/statistical-work-areas/ae-waiting-times-and-activity/

**Licence:** Contains public sector information licensed under the Open Government Licence v3.0.

**Bundled snapshot:** October 2024 to September 2026, added 26 November 2026.

**Provenance:** these copies were taken from a third-party public repository (github.com/bekir35-on/nhs-ae-analysis), not directly from NHS England. The `source_url` column in `data/manifest.csv` is the official address that repository recorded for each file. They are marked `third_party_copy` until `python -m pipeline.download` confirms them. A fingerprint proves a file has not changed since it was added here, not that it matched the original.

**Checks done on the snapshot:** provider rows reconcile with each file's TOTAL row. September 2026 England figures (2,444,743 attendances, 74.4% within four hours) match the headline as reported by other sources; compare them with NHS England's statistical commentary yourself before quoting them.

**Simulated data:** files made by `run.py --scenario` are invented for teaching, stay in `build/`, and must not be quoted.
