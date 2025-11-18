from urllib.parse import urljoin, urlparse
import requests

def absolutize(base: str, hrefs: list[str]) -> list[str]:
    out = []
    for h in hrefs:
        if not h or h.startswith("#"): continue
        u = urljoin(base, h)
        if u.startswith(("http://","https://")): out.append(u)
    return out

def same_origin_only(urls: list[str], origin_host: str) -> list[str]:
    return [u for u in urls if urlparse(u).netloc.endswith(origin_host)]

def check_urls(urls: list[str], user_agent="peony-playwright/1.0", timeout=10):
    bad = []
    s = requests.Session()
    s.headers.update({"User-Agent": user_agent})
    for u in urls:
        try:
            r = s.head(u, timeout=timeout, allow_redirects=True)
            if r.status_code == 405:
                r = s.get(u, timeout=timeout)
            if r.status_code >= 400:
                bad.append((u, r.status_code))
        except Exception as e:
            bad.append((u, str(e)))
    return bad
