from pathlib import Path

def run_axe(page, axe_path: Path, scope_selector: str = "#mw-content-text", wcag_tags=("wcag2a","wcag2aa")):
    js = axe_path.read_text(encoding="utf-8")
    page.add_script_tag(content=js)
    return page.evaluate(f"""
      async () => {{
        const ctx = document.querySelector("{scope_selector}") || document.body;
        return await axe.run(ctx, {{ resultTypes: ['violations'], runOnly: {{ type: 'tag', values: {list(wcag_tags)} }} }});
      }}
    """)
