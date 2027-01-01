from pathlib import Path

import pytest

from edge_stats.run_folder import RunFolder, load_run


@pytest.fixture
def run() -> RunFolder:
    """The 10-trade fixture worked out in tests/data/fixture_by_hand.md."""
    return load_run(Path(__file__).parent / "data" / "fixture_run")
