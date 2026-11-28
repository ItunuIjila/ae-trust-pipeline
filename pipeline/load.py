"""Load every stored file version into DuckDB, after checking its fingerprint."""
from pathlib import Path

import duckdb
import pandas as pd

from pipeline.common import COLUMNS, parse_csv, period_of, read_manifest, sha256


def load(data_dir: Path, database: Path) -> int:
    frames = []
    entries = read_manifest(data_dir)
    if not entries:
        raise SystemExit(f"No manifest found in {data_dir}")
    for seq, entry in enumerate(entries, start=1):
        content = (data_dir / "raw" / entry["file"]).read_bytes()
        if sha256(content) != entry["sha256"]:
            raise SystemExit(f"STOP: {entry['file']} no longer matches its recorded fingerprint. "
                             "Someone or something edited a raw file.")
        rows = parse_csv(content)
        if period_of(rows) != entry["period"]:
            raise SystemExit(f"STOP: {entry['file']} is listed under the wrong month.")
        frame = pd.DataFrame(rows, columns=list(COLUMNS.values())).astype(str)
        frame = frame.assign(period=entry["period"], version_seq=seq, source_file=entry["file"],
                             sha256=entry["sha256"], added_on=entry["added_on"],
                             provenance=entry["provenance"])
        frames.append(frame)
    everything = pd.concat(frames, ignore_index=True)
    database.parent.mkdir(parents=True, exist_ok=True)
    database.unlink(missing_ok=True)  # always rebuild from the raw files
    with duckdb.connect(str(database)) as con:
        con.register("everything", everything)
        con.execute("create schema raw")
        con.execute("create table raw.ae_monthly as select * from everything")
    return len(everything)
