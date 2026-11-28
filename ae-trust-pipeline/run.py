"""One command to rebuild everything:  python run.py

Try a failure on purpose:            python run.py --scenario duplicate
"""
import argparse
import os
import subprocess
import sys

from pipeline.common import ROOT
from pipeline.load import load
from pipeline.scenarios import SCENARIOS, prepare


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenario", choices=sorted(SCENARIOS),
                        help="run on a deliberately altered COPY of the data")
    args = parser.parse_args()

    data_dir, out = ROOT / "data", ROOT / "build" / "real"
    if args.scenario:
        out = ROOT / "build" / args.scenario
        data_dir = prepare(args.scenario, out)
        print(f"SIMULATED DATA ({args.scenario}): {SCENARIOS[args.scenario]}")
    out.mkdir(parents=True, exist_ok=True)
    (out / "run_results.json").unlink(missing_ok=True)
    database = out / "warehouse.duckdb"
    database.unlink(missing_ok=True)
    print(f"Loaded {load(data_dir, database):,} raw rows")

    env = {**os.environ, "AE_DB": str(database), "DBT_SEND_ANONYMOUS_USAGE_STATS": "false"}
    result = subprocess.run(
        [sys.executable, "-c", "from dbt.cli.main import cli; cli()", "build",
         "--project-dir", str(ROOT / "dbt"), "--profiles-dir", str(ROOT / "dbt"),
         "--target-path", str(out), "--log-path", str(out / "logs")],
        env=env, cwd=ROOT)
    flag = f" -- --build {args.scenario}" if args.scenario else ""
    print(f"\n{'All checks passed.' if result.returncode == 0 else 'CHECKS FAILED.'}"
          f"  Dashboard: streamlit run app.py{flag}")
    sys.exit(result.returncode)


if __name__ == "__main__":
    main()
