"""The README quotes numbers from the notebook. These tests keep the two in step."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
README = (ROOT / "README.md").read_text(encoding="utf-8")
SUMMARY = json.loads((ROOT / "results" / "summary.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("key", sorted(SUMMARY["readme"]))
def test_the_readme_quotes_each_result_as_the_notebook_wrote_it(key: str) -> None:
    assert SUMMARY["readme"][key] in README


def test_the_results_identify_the_data_they_come_from() -> None:
    data = SUMMARY["data"]

    assert data["period"] == ["2006-01-03", "2025-12-31"]
    assert len(data["files"]) == 2
    for file in data["files"].values():
        assert re.fullmatch(r"[0-9a-f]{64}", file["sha256"])
        assert file["url"].startswith("https://mba.tuck.dartmouth.edu/")
    assert re.fullmatch(r"[0-9a-f]{64}", data["period_fingerprint"])
