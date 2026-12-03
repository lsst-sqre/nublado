"""pytest fixtures for Nublado tests."""

from collections.abc import Iterator
from pathlib import Path

import pytest
import respx
from rubin.repertoire import Discovery, register_mock_discovery

from .support.data import NubladoData
from .support.gar import MockArtifactRegistry, patch_artifact_registry


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        "--update-test-data",
        action="store_true",
        default=False,
        help="Overwrite expected test output with current results",
    )


def pytest_collection_modifyitems(
    config: pytest.Config, items: list[pytest.Item]
) -> None:
    for item in items:
        item.add_marker(pytest.mark.httpx2(assert_all_called=False))


@pytest.fixture
def data(request: pytest.FixtureRequest) -> NubladoData:
    update = request.config.getoption("--update-test-data")
    return NubladoData(Path(__file__).parent / "data", update_test_data=update)


@pytest.fixture(autouse=True)
def mock_discovery(
    httpx2_mock: respx.Router, monkeypatch: pytest.MonkeyPatch
) -> Discovery:
    monkeypatch.setenv("REPERTOIRE_BASE_URL", "https://example.com/repertoire")
    path = Path(__file__).parent / "data" / "discovery.json"
    return register_mock_discovery(httpx2_mock, path)


@pytest.fixture
def mock_gar() -> Iterator[MockArtifactRegistry]:
    with patch_artifact_registry() as mock:
        yield mock
