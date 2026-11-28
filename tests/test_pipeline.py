from pipeline.common import ROOT, read_manifest, sha256
from pipeline.download import csv_links, record


def test_links_are_found_and_made_absolute():
    html = '<a href="/files/a.csv">A</a> <a href="https://x.org/b.CSV">B</a> <a href="c.xls">C</a>'
    assert csv_links(html, "https://x.org/page/") == ["https://x.org/files/a.csv",
                                                      "https://x.org/b.CSV"]


def test_downloader_confirms_then_detects_revision(tmp_path):
    entry = read_manifest(ROOT / "data")[-1]
    content = (ROOT / "data" / "raw" / entry["file"]).read_bytes()
    (tmp_path / "raw").mkdir()
    assert "new month" in record(tmp_path, "u", content)
    assert "unchanged" in record(tmp_path, "u", content)
    assert "REVISED" in record(tmp_path, "u", content.replace(b"HULL", b"Hull"))
    assert len(read_manifest(tmp_path)) == 2


def test_bundled_files_match_fingerprints():
    for entry in read_manifest(ROOT / "data"):
        assert sha256((ROOT / "data" / "raw" / entry["file"]).read_bytes()) == entry["sha256"]
