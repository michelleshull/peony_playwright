import pytest
from utils.perf import nav_timing

@pytest.mark.perf
def test_perf_budget(article):
    metrics = nav_timing(article.page)
    assert metrics["dcl"] < 8000, f"DCL too high: {metrics['dcl']:.0f} ms"
