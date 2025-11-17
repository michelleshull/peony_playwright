from __future__ import annotations
import re
import sys
from urllib.parse import urljoin, urlparse

import pytest
import requests
from colorama import Fore, Style

@pytest.mark.perf
def test_page_load_time(page, nav_timing, target_url):
    nav_timing.start()
    response = page.goto(target_url, wait_until="domcontentloaded", timeout=60000)
    assert response is not None and response.ok, "Navigation failed or returned non-OK response"
    page.wait_for_load_state("networkidle")
    ms = nav_timing.stop_ms()


    # Soft budget example: 3500 ms for DOMContentLoaded on desktop Wikipedia
    print(f"\n{Fore.CYAN}Load time: {ms:.0f} ms{Style.RESET_ALL}")
    assert ms < 8000, f"Page took {ms:.0f} ms (> 8000 ms budget)"


@pytest.mark.perf
def test_navigation_timing_api(page, target_url):
    page.goto(target_url, wait_until="domcontentloaded")
    nav = page.evaluate("""
        () => {
            const entry = performance.getEntriesByType('navigation')[0];
            if (!entry) return null;
            return {
                domContentLoaded: entry.domContentLoadedEventEnd - entry.startTime,
                loadEvent: entry.loadEventEnd - entry.startTime,
                ttfb: entry.responseStart - entry.startTime,
            };
        }
    """)
    assert nav is not None, "Navigation Timing entry missing"
    print(f"\nTTFB: {nav['ttfb']:.0f} ms, DCL: {nav['domContentLoaded']:.0f} ms, load: {nav['loadEvent']:.0f} ms")
    assert nav["domContentLoaded"] < 8000

def _same_origin(a: str, b: str) -> bool:
    pa, pb = urlparse(a), urlparse(b)
    return (pa.scheme, pa.netloc) == (pb.scheme, pb.netloc)

@pytest.mark.links
def test_no_broken_links(page, target_url, pytestconfig):
    page.goto(target_url, wait_until="domcontentloaded")


    # Collect article-body links only to avoid nav/footer noise
    links = page.evaluate(
        """
        () => Array.from(document.querySelectorAll('#mw-content-text a[href]'))
        .map(a => a.getAttribute('href'))
        """
    )
    assert links and isinstance(links, list)


    # Normalize hrefs
    absolute = []
    for href in links:
        if not href or href.startswith('#'):
            continue
        absolute.append(urljoin(target_url, href))


    # Keep same-origin Wikipedia links and http(s) only
    absolute = [u for u in absolute if u.startswith('http') and 'wikipedia.org' in urlparse(u).netloc]


    max_links = int(pytestconfig.getoption("--max-links"))
    sample = absolute[:max_links]


    bad = []
    s = requests.Session()
    s.headers.update({"User-Agent": "peony-playwright/1.0 (learning project)"})
    for url in sample:
        try:
            r = s.head(url, timeout=10, allow_redirects=True)
            # Some endpoints don’t support HEAD well; fallback to GET on 405
            if r.status_code == 405:
                r = s.get(url, timeout=10)
            if r.status_code >= 400:
                bad.append((url, r.status_code))
        except Exception as e:
            bad.append((url, str(e)))


    if bad:
        msg = "\n".join(f"{u} -> {code}" for u, code in bad)
        pytest.fail(f"Broken links ({len(bad)}/{len(sample)}):\n{msg}")

@pytest.mark.a11y
def test_accessibility_with_axe(page, axe_js, target_url, pytestconfig):
    page.goto(target_url, wait_until="domcontentloaded")

    # Inject axe
    page.add_script_tag(content=axe_js)

    # Limit scope to main content to reduce noise
    results = page.evaluate(
        """
        async () => {
        await new Promise(r => requestAnimationFrame(r));
        const ctx = document.querySelector('#mw-content-text') || document.body;
        return await axe.run(ctx, {
        resultTypes: ['violations'],
        runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa'] }
        });
        }
        """
    )


    assert results and 'violations' in results


    # Parse severity threshold
    order = ['minor', 'moderate', 'serious', 'critical']
    level = str(pytestconfig.getoption('--a11y-fail-level')).lower()
    try:
        threshold_index = order.index(level)
    except ValueError:
        threshold_index = order.index('serious')


    viols = []
    for v in results['violations']:
        impact = (v.get('impact') or 'minor').lower()
        if order.index(impact) >= threshold_index:
            viols.append(v)


    if viols:
        summary_lines = []
        for v in viols[:10]:
            summary_lines.append(f"- {v['id']} ({v.get('impact')}): {v['help']} [nodes={len(v['nodes'])}]")
        details = "\n".join(summary_lines)
        pytest.fail(f"A11y violations at/above '{level}': {len(viols)} found\n{details}")