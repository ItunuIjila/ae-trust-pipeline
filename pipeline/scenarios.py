"""Deliberately broken or revised copies of the data, for exercises. Real files are never touched."""
import shutil
from pathlib import Path

from pipeline.common import ROOT, read_manifest, sha256, write_manifest

SCENARIOS = {
    "revision": "the latest month is republished with 100 more Hull breaches",
    "duplicate": "one provider row appears twice",
    "negative": "one count is negative",
    "missing-month": "a whole month disappears",
    "tampered": "a raw file is edited after it was recorded",
}


def _rows(path: Path) -> list[list[str]]:
    # These files contain no quoted commas, so a plain split keeps every other byte unchanged.
    return [line.split(",") for line in path.read_bytes().decode("cp1252").split("\n")]


def _bytes(rows: list[list[str]]) -> bytes:
    return "\n".join(",".join(row) for row in rows).encode("cp1252")


def _add(rows, code: str, column: int, amount: int) -> None:
    """Change a provider's value and the TOTAL row with it."""
    for row in rows:
        if len(row) > 1 and row[1].strip() in (code, "TOTAL"):
            end = "\r" if row[column].endswith("\r") else ""
            row[column] = str(int(row[column]) + amount) + end


def prepare(name: str, out: Path) -> Path:
    data_dir = out / "data"
    shutil.rmtree(data_dir, ignore_errors=True)
    shutil.copytree(ROOT / "data", data_dir)
    entries = read_manifest(data_dir)
    latest_period = max(e["period"] for e in entries)
    latest = [e for e in entries if e["period"] == latest_period][-1]
    path = data_dir / "raw" / latest["file"]
    rows = _rows(path)
    hull = next(i for i, r in enumerate(rows) if len(r) > 1 and r[1] == "RWA")

    if name == "missing-month":
        months = sorted({e["period"] for e in entries})
        write_manifest(data_dir, [e for e in entries if e["period"] != months[len(months) // 2]])
        return data_dir
    if name == "tampered":
        _add(rows, "RWA", 10, -500)
        path.write_bytes(_bytes(rows))  # fingerprint deliberately left stale
        return data_dir

    if name == "revision":
        _add(rows, "RWA", 10, 100)  # column 10: over 4 hours, Type 1
    elif name == "duplicate":
        for column in range(4, 22):  # keep TOTAL consistent so only the duplicate check can notice
            _add(rows, "TOTAL", column, int(rows[hull][column]))
        rows.insert(hull, list(rows[hull]))
    elif name == "negative":
        # column 6: other-department attendances. TOTAL moves too, so the file still adds up.
        _add(rows, "RWA", 6, -2 * int(rows[hull][6]))

    content = _bytes(rows)
    new = dict(latest, sha256=sha256(content), file=f"SIMULATED_{name}.csv", provenance="simulated")
    (data_dir / "raw" / new["file"]).write_bytes(content)
    if name == "revision":
        entries.append(new)
    else:
        entries[entries.index(latest)] = new
    write_manifest(data_dir, entries)
    return data_dir
