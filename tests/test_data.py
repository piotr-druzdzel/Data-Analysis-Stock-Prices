from __future__ import annotations

import hashlib
import zipfile
from pathlib import Path

import pandas as pd
import pytest

from marketstudy import crsp_vintage, fetch, fingerprint, read_returns, sha256

# A miniature of a Kenneth R. French Data Library file: a header, two tables of daily
# returns in percent, missing values coded -99.99, Windows line endings, a footer.
LIBRARY_FILE = """This file was created using the 202610 CRSP database.
It contains value- and equal-weighted returns for 2 industry portfolios.

Missing data are indicated by -99.99 or -999.


  Average Value Weighted Returns -- Daily
,Banks,Softw
20200102,   1.50, -99.99
20200103,  -0.25,   2.00


  Average Equal Weighted Returns -- Daily
,Banks,Softw
20200102,   9.00,   9.00
20200103,   9.00,  -999

Copyright 2026 Eugene F. Fama and Kenneth R. French
""".replace("\n", "\r\n")


@pytest.fixture
def library_zip(tmp_path: Path) -> Path:
    path = tmp_path / "industries_CSV.zip"
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("industries.csv", LIBRARY_FILE)
    return path


def test_read_returns_reads_the_named_table_in_fractions_with_gaps_as_nan(
    library_zip: Path,
) -> None:
    returns = read_returns(library_zip, "Average Value Weighted Returns -- Daily")

    assert returns.columns.tolist() == ["Banks", "Softw"]
    assert returns.index.tolist() == [pd.Timestamp("2020-01-02"), pd.Timestamp("2020-01-03")]
    assert returns["Banks"].tolist() == pytest.approx([0.015, -0.0025])
    assert pd.isna(returns["Softw"].iloc[0])
    assert returns.loc["2020-01-03", "Softw"] == pytest.approx(0.02)


def test_read_returns_without_a_section_reads_the_first_table(library_zip: Path) -> None:
    first = read_returns(library_zip)
    equal_weighted = read_returns(library_zip, "Average Equal Weighted Returns -- Daily")

    assert first["Banks"].tolist() == pytest.approx([0.015, -0.0025])
    assert equal_weighted["Banks"].tolist() == pytest.approx([0.09, 0.09])
    assert pd.isna(equal_weighted["Softw"].iloc[1])
    with pytest.raises(ValueError, match="no table"):
        read_returns(library_zip, "Number of Firms in Portfolios")


def test_crsp_vintage_names_the_release_the_file_was_built_from(library_zip: Path) -> None:
    assert crsp_vintage(library_zip) == "202610"


def test_sha256_of_a_file(tmp_path: Path) -> None:
    path = tmp_path / "file.bin"
    path.write_bytes(b"returns")

    assert sha256(path) == hashlib.sha256(b"returns").hexdigest()


def test_fingerprint_ignores_noise_below_the_published_precision_but_not_revisions() -> None:
    frame = pd.DataFrame(
        {"a": [0.015, -0.0025]}, index=pd.to_datetime(["2020-01-02", "2020-01-03"])
    )

    assert fingerprint(frame) == fingerprint(frame + 1e-12)
    assert fingerprint(frame) != fingerprint(frame + 1e-4)


def test_fetch_downloads_once_and_then_uses_the_cached_file(tmp_path: Path) -> None:
    source = tmp_path / "source" / "file_CSV.zip"
    source.parent.mkdir()
    source.write_bytes(b"first")
    cache = tmp_path / "data"

    path = fetch(source.as_uri(), cache)
    source.write_bytes(b"second")
    again = fetch(source.as_uri(), cache)

    assert path == again == cache / "file_CSV.zip"
    assert path.read_bytes() == b"first"
    assert not list(cache.glob("*.part"))
