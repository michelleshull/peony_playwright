import pytest
from urllib.parse import urlparse
from utils.links import absolutize, same_origin_only, check_urls

@pytest.mark.links
def test_same_origin_links_ok(article, pytestconfig):
    hrefs = article.main_links()
    urls = absolutize(article.url, hrefs)
    host = urlparse(article.url).netloc
    urls = same_origin_only(urls, origin_host=host)
    cap = int(pytestconfig.getoption("--max-links"))
    sample = urls[:cap]
    bad = check_urls(sample)
    assert not bad, f"Broken links: {bad[:10]}"
