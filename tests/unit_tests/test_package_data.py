"""The CRS table must be in the wheel (ADR 0004, item 4).

Builds a wheel without network access. It is skipped where there is no `pyproject.toml` (the tests of the
sources only) or no `build` module; run it where the project is built.
"""

import pathlib
import subprocess
import sys
import zipfile

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]


def test_the_wheel_contains_the_crs_table(tmp_path: pathlib.Path):
    if not (ROOT / "pyproject.toml").exists():
        pytest.skip("no pyproject.toml next to the tests")
    pytest.importorskip("build")
    result = subprocess.run(
        [sys.executable, "-m", "build", "--wheel", "--no-isolation", "--outdir", str(tmp_path), str(ROOT)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr[-2000:]
    wheel = next(tmp_path.glob("*.whl"))
    assert "ergaleiothiki/crs/crs_table.json" in zipfile.ZipFile(wheel).namelist()
