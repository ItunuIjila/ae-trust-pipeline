"""Fetch monthly files from NHS England and keep every version ever seen.

Nothing is overwritten. A revised month is saved as a new file beside the old one.
"""
import argparse
import re
import urllib.request
from datetime import date
from html import unescape
from urllib.parse import urljoin

from pipeline.common import ROOT, parse_csv, period_of, read_manifest, sha256, write_manifest

BASE = ("https://www.england.nhs.uk/statistics/statistical-work-areas/"
        "ae-waiting-times-and-activity/ae-attendances-and-emergency-admissions-{}/")


def fetch(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "ae-trust-pipeline (teaching project)"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read()


def csv_links(html: str, page_url: str) -> list[str]:
    links = re.findall(r'href=["\']([^"\']+\.csv)["\']', html, flags=re.IGNORECASE)
    return list(dict.fromkeys(urljoin(page_url, unescape(link)) for link in links))


def record(data_dir, url: str, content: bytes) -> str:
    """Store one downloaded file and say what happened to it."""
    period = period_of(parse_csv(content))
    digest = sha256(content)
    entries = read_manifest(data_dir)
    versions = [e for e in entries if e["period"] == period]
    if versions and versions[-1]["sha256"] == digest:
        if versions[-1]["provenance"] == "nhs_england":
            return f"{period}: unchanged"
        versions[-1].update(provenance="nhs_england", source_url=url)
        write_manifest(data_dir, entries)
        return f"{period}: CONFIRMED, bundled copy is identical to the NHS England file"
    name = f"ae_{period}_{digest[:8]}.csv"
    (data_dir / "raw" / name).write_bytes(content)
    entries.append({"period": period, "file": name, "sha256": digest,
                    "added_on": date.today().isoformat(),
                    "provenance": "nhs_england", "source_url": url})
    write_manifest(data_dir, entries)
    return f"{period}: REVISED, new version saved" if versions else f"{period}: new month added"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("years", nargs="*", default=["2024-25", "2025-26", "2026-27"],
                        help="financial years, for example 2026-27")
    parser.add_argument("--since", default="2024-10", help="ignore months before YYYY-MM")
    args = parser.parse_args()
    data_dir = ROOT / "data"
    failures = 0
    for year in args.years:
        page = BASE.format(year)
        try:
            links = csv_links(fetch(page).decode("utf-8", "replace"), page)
        except OSError as error:
            print(f"{year}: could not open the page ({error})")
            failures += 1
            continue
        if not links:
            print(f"{year}: no CSV links found. Has the page layout changed?")
            failures += 1
        for url in links:
            try:
                content = fetch(url)
                if period_of(parse_csv(content)) >= args.since:
                    print(record(data_dir, url, content))
            except (OSError, ValueError) as error:
                print(f"SKIPPED {url}: {error}")
                failures += 1
    if failures:
        raise SystemExit(f"{failures} problem(s). See messages above.")


if __name__ == "__main__":
    main()
