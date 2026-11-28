"""Shared helpers: file fingerprints, the manifest, and the expected file layout."""
import csv
import hashlib
import io
import re
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIELDS = ["period", "file", "sha256", "added_on", "provenance", "source_url"]

# Source column name -> short name used in the database.
COLUMNS = {
    "Period": "period_label",
    "Org Code": "org_code",
    "Parent Org": "region",
    "Org name": "org_name",
    "A&E attendances Type 1": "att_type1",
    "A&E attendances Type 2": "att_type2",
    "A&E attendances Other A&E Department": "att_other",
    "A&E attendances Booked Appointments Type 1": "att_booked_type1",
    "A&E attendances Booked Appointments Type 2": "att_booked_type2",
    "A&E attendances Booked Appointments Other Department": "att_booked_other",
    "Attendances over 4hrs Type 1": "over4_type1",
    "Attendances over 4hrs Type 2": "over4_type2",
    "Attendances over 4hrs Other Department": "over4_other",
    "Attendances over 4hrs Booked Appointments Type 1": "over4_booked_type1",
    "Attendances over 4hrs Booked Appointments Type 2": "over4_booked_type2",
    "Attendances over 4hrs Booked Appointments Other Department": "over4_booked_other",
    "Patients who have waited 4-12 hs from DTA to admission": "wait_4_12h",
    "Patients who have waited 12+ hrs from DTA to admission": "wait_12h_plus",
    "Emergency admissions via A&E - Type 1": "adm_type1",
    "Emergency admissions via A&E - Type 2": "adm_type2",
    "Emergency admissions via A&E - Other A&E department": "adm_other",
    "Other emergency admissions": "adm_non_ae",
}


def sha256(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def parse_csv(content: bytes) -> list[dict]:
    """Read one monthly file. Fails loudly if the column layout has changed."""
    try:
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = content.decode("cp1252")
    reader = csv.DictReader(io.StringIO(text))
    header = [h.strip() for h in (reader.fieldnames or [])]
    if header != list(COLUMNS):
        missing = sorted(set(COLUMNS) - set(header))
        extra = sorted(set(header) - set(COLUMNS))
        raise ValueError(f"Column layout changed. Missing: {missing}. Unexpected: {extra}.")
    return [{COLUMNS[k.strip()]: (v or "").strip() for k, v in row.items()} for row in reader]


def period_of(rows: list[dict]) -> str:
    """Take the reporting month from the file's contents, never from its file name."""
    found = set()
    for row in rows:
        match = re.fullmatch(r"MSITAE-([A-Z]+)-(\d{4})", row["period_label"].upper())
        if match:
            found.add(datetime.strptime(f"{match[1]} {match[2]}", "%B %Y").strftime("%Y-%m"))
    if len(found) != 1:
        raise ValueError(f"Expected exactly one reporting month, found {sorted(found)}")
    return found.pop()


def read_manifest(data_dir: Path) -> list[dict]:
    path = data_dir / "manifest.csv"
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def write_manifest(data_dir: Path, entries: list[dict]) -> None:
    with (data_dir / "manifest.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(entries)
