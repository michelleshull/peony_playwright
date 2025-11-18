from __future__ import annotations
from pathlib import Path
import pytest
from tests.pages.wikipedia_article import WikipediaArticlePage

def pytest_addoption(parser):
    parser.addoption("--target-url", default="https://en.wikipedia.org/wiki/Peony")
    parser.addoption("--max-links", default="50")
    parser.addoption("--a11y-fail-level", default="serious")

@pytest.fixture(scope="session")
def target_url(pytestconfig) -> str:
    return str(pytestconfig.getoption("--target-url"))

@pytest.fixture(scope="session")
def axe_path() -> Path:
    p = Path(__file__).parent / "assets" / "axe.min.js"
    if not p.exists():
        raise FileNotFoundError(f"Missing axe at {p}")
    return p

@pytest.fixture()
def article(page, target_url) -> WikipediaArticlePage:
    return WikipediaArticlePage(page, target_url).open()
