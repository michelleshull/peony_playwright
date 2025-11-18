import pytest
from utils.a11y.py import run_axe

@pytest.mark.a11y
def test_a11y_serious_or_worse(article, axe_path, pytestconfig):
    results = run_axe(article.page, axe_path)
    order = ["minor","moderate","serious","critical"]
    level = str(pytestconfig.getoption("--a11y-fail-level")).lower()
    try:
        idx = order.index(level)
    except ValueError:
        idx = order.index("serious")
    viols = [v for v in results["violations"] if order.index((v.get("impact") or "minor").lower()) >= idx]
    assert not viols, "A11y violations >= threshold:\n" + "\n".join(
        f"- {v['id']} ({v.get('impact')}): {v['help']} x{len(v['nodes'])}" for v in viols[:10]
    )
