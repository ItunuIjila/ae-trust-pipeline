"""Build the warehouse: load the raw files into DuckDB, then run dbt (models and tests)."""
import os
import subprocess
import sys

from pipeline.common import ROOT
from pipeline.load import load
from pipeline.scenarios import SCENARIOS, prepare


def build(scenario: str | None = None) -> int:
    """Return dbt's exit code: 0 when every check passed."""
    data_dir, out = ROOT / "data", ROOT / "build" / "real"
    if scenario:
        out = ROOT / "build" / scenario
        data_dir = prepare(scenario, out)
        print(f"SIMULATED DATA ({scenario}): {SCENARIOS[scenario]}")
    out.mkdir(parents=True, exist_ok=True)
    (out / "run_results.json").unlink(missing_ok=True)
    database = out / "warehouse.duckdb"
    database.unlink(missing_ok=True)
    print(f"Loaded {load(data_dir, database):,} raw rows")

    env = {**os.environ, "AE_DB": str(database), "DBT_SEND_ANONYMOUS_USAGE_STATS": "false"}
    return subprocess.run(
        [sys.executable, "-c", "from dbt.cli.main import cli; cli()", "build",
         "--project-dir", str(ROOT / "dbt"), "--profiles-dir", str(ROOT / "dbt"),
         "--target-path", str(out), "--log-path", str(out / "logs")],
        env=env, cwd=ROOT).returncode
