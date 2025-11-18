from __future__ import annotations

def nav_timing(page) -> dict[str, float]:
    data = page.evaluate("""
      () => {
        const e = performance.getEntriesByType('navigation')[0];
        if (!e) return null;
        return {
          ttfb: e.responseStart - e.startTime,
          dcl:  e.domContentLoadedEventEnd - e.startTime,
          load: e.loadEventEnd - e.startTime
        }
      }
    """)
    assert data, "Navigation Timing missing"
    return data
