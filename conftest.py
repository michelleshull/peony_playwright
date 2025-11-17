from __future__ import annotations
import time
from pathlib import Path
import pytest


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption("--max-links", action="store", default="50", help="Max links to check")
    parser.addoption(
        "--a11y-fail-level",
        action="store",
        default="serious",
        help="axe severity at/above which to fail (minor, moderate, serious, critical)",
    )
    parser.addoption(
        "--target-url",
        action="store",
        default="https://en.wikipedia.org/wiki/Peony",
        help="Target page",
    )


@pytest.fixture(scope="session")
def target_url(pytestconfig: pytest.Config) -> str:
    return str(pytestconfig.getoption("--target-url"))


@pytest.fixture(scope="session")
def axe_js() -> str:
    axe_path = Path(__file__).parent / "assets" / "axe.min.js"
    if not axe_path.exists():
        raise FileNotFoundError(
            f"Missing {axe_path}. Download axe.min.js from Deque/CDN and place it there."
        )
    return axe_path.read_text(encoding="utf-8")


@pytest.fixture()
def nav_timing():
    """Helper to time navigation using perf counters."""
    class NavTimer:
        def start(self):
            self._t0 = time.perf_counter()

        def stop_ms(self) -> float:
            return (time.perf_counter() - self._t0) * 1000.0

    return NavTimer()