"""Self-contained HTML report rendering."""
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from ..analysis import FlakeResult

def render_html(result: "FlakeResult") -> str:
    """Render a FlakeResult as a single self-contained HTML report."""
    k = result.kpis()
    share = k.get("flake_red_share")
    share_s = f"{share:.0%}" if share is not None else "n/a"
    rows = "".join(
        f"<tr><td>{r['test_id']}</td><td>{r['class']}</td>"
        f"<td>{r['flake_commit_rate'] if r['flake_commit_rate'] is not None else 'n/a'}</td>"
        f"<td>{r['mixed_commits']}</td><td>{r['retry_waste_ms']:.0f}</td></tr>"
        for _, r in result.tests.iterrows())
    warnings = "".join(f"<li>{w}</li>" for w in result.warnings)
    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>flake-finder report</title>
<style>
body{{font-family:system-ui,sans-serif;margin:2rem;max-width:900px}}
table{{border-collapse:collapse;width:100%}}
th,td{{border:1px solid #ddd;padding:8px;text-align:left}}
th{{background:#f5f5f5}}
.badge{{display:inline-block;padding:2px 8px;border-radius:4px;font-size:12px}}
.FLAKY{{background:#fee}}.SUSPECT{{background:#ffe}}.STABLE{{background:#efe}}.FAILING{{background:#eef}}
</style></head><body>
<h1>flake-finder report</h1>
<p>as_of: {k.get('as_of')} | window: {k.get('window_days')} days</p>
<div class="kpi"><strong>{k.get('flake_red_runs')}</strong> of <strong>{k.get('red_runs')}</strong> red runs ({share_s}) caused only by flaky tests</div>
<h2>Tests</h2>
<table><tr><th>test_id</th><th>class</th><th>flake_commit_rate</th><th>mixed_commits</th><th>retry_waste_ms</th></tr>{rows}</table>
<h2>Warnings</h2><ul>{warnings}</ul>
</body></html>'''
