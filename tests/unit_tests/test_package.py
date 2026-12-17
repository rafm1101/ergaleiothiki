"""Importing the package changes nothing (ADR 0004)."""

import logging
import subprocess
import sys


def test_importing_the_package_adds_no_logging_handler_and_no_third_party_module():
    code = (
        "import logging, sys\n"
        "before = list(logging.getLogger().handlers)\n"
        "import ergaleiothiki\n"
        "assert logging.getLogger().handlers == before, 'a handler was added'\n"
        "assert logging.getLogger().level == logging.WARNING, 'the level changed'\n"
        "loaded = {name.split('.')[0] for name in sys.modules}\n"
        "assert not loaded & {'pandas', 'pyproj', 'shapely', 'geopandas'}, loaded\n"
    )
    result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=False)
    assert result.returncode == 0, result.stderr


def test_the_public_names_are_exported_explicitly():
    import ergaleiothiki.atlas
    import ergaleiothiki.perdix

    assert "AreaGCS" in ergaleiothiki.perdix.__all__
    assert "compute_geodesic_distance" in ergaleiothiki.atlas.__all__
    assert logging.getLogger("ergaleiothiki").handlers == []
