"""Download, verify and read the return files of the Kenneth R. French Data Library.

The library publishes daily returns of US industry portfolios and of the whole market,
computed from CRSP data, dividends included. Its terms allow using the data to produce
summary statistics and charts, but not redistributing it, so the files are downloaded at
run time into a local cache and never committed.
"""

from __future__ import annotations

import hashlib
import io
import re
import shutil
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

LIBRARY = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
INDUSTRIES = LIBRARY + "49_Industry_Portfolios_daily_CSV.zip"
FACTORS = LIBRARY + "F-F_Research_Data_Factors_daily_CSV.zip"

VALUE_WEIGHTED = "Average Value Weighted Returns -- Daily"
MISSING = (-99.99, -999.0)


def fetch(url: str, folder: Path) -> Path:
    """Download ``url`` into ``folder`` unless it is already there, and return its path.

    The file is written under a temporary name first, so an interrupted download never
    leaves a truncated file that looks complete.
    """
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / url.rsplit("/", 1)[-1]
    if target.exists():
        return target
    partial = target.with_name(target.name + ".part")
    request = urllib.request.Request(url, headers={"User-Agent": "marketstudy"})
    with urllib.request.urlopen(request, timeout=120) as response, partial.open("wb") as out:
        shutil.copyfileobj(response, out)
    partial.replace(target)
    return target


def sha256(path: Path) -> str:
    """SHA-256 of a file, to tell whether a cached download is the one the results came from."""
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def _text(path: Path) -> str:
    """The one CSV file inside a library zip, as text."""
    with zipfile.ZipFile(path) as archive:
        names = [name for name in archive.namelist() if name.lower().endswith(".csv")]
        if len(names) != 1:
            raise ValueError(f"expected one CSV file in {path.name}, found {names}")
        return archive.read(names[0]).decode("ascii")


def crsp_vintage(path: Path) -> str:
    """The CRSP release a library file was built from, e.g. ``"202610"`` for October 2026."""
    found = re.search(r"(\d{6}) CRSP database", _text(path))
    if found is None:
        raise ValueError(f"no CRSP release named in {path.name}")
    return found.group(1)


def read_returns(path: Path, section: str | None = None) -> pd.DataFrame:
    """Read one table of daily returns from a library zip.

    The files hold one or more tables, each a title line, a header line starting with a
    comma and one line per day (``YYYYMMDD`` and returns in percent). With ``section=None``
    the first table is read. Returns are converted to fractions (1.5 -> 0.015) and the
    library's missing-value codes to NaN.
    """
    lines = _text(path).splitlines()
    if section is None:
        start = next((i for i, line in enumerate(lines) if line.startswith(",")), None)
    else:
        titles = [i for i, line in enumerate(lines) if line.strip() == section]
        start = titles[0] + 1 if titles else None
    if start is None:
        raise ValueError(f"no table {section!r} in {path.name}" if section else "no table")
    end = start + 1
    while end < len(lines) and lines[end].strip():
        end += 1

    csv = io.StringIO("\n".join(lines[start:end]))
    table = pd.read_csv(csv, index_col=0, skipinitialspace=True)
    table.index = pd.to_datetime(table.index.astype(str).str.strip(), format="%Y%m%d")
    table.index.name = "date"
    table.columns = [str(column).strip() for column in table.columns]
    returns: pd.DataFrame = table.astype(float).replace(list(MISSING), np.nan) / 100
    return returns


def fingerprint(frame: pd.DataFrame) -> str:
    """SHA-256 of a table's values, rounded to the precision the library publishes.

    The library rewrites its files every month as new data arrive, so the file checksum
    changes. The fingerprint of the analysed period only changes if past returns are revised.
    """
    text = frame.to_csv(float_format="%.6f", lineterminator="\n")
    return hashlib.sha256(text.encode()).hexdigest()
