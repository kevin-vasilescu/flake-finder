"""Markdown report rendering."""
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from ..analysis import FlakeResult

def render_markdown(result: "FlakeResult") -> str:
    """Render a FlakeResult as a Markdown report."""
    k = result.kpis()
    lines = ["# flake-finder report", "",
             f"- as_of: {k.get('as_of')}", f"- window_days: {k.get('window_days')}",
             f"- runs: {k.get('runs')}", f"- red_runs: {k.get('red_runs')}",
             f"- flake_red_runs: {k.get('flake_red_runs')}", ""]
    share = k.get("flake_red_share")
    if share is not None:
        lines.append(f"**{k['flake_red_runs']} of {k['red_runs']} red runs "
                     f"({share:.0%}) were caused only by flaky tests.**")
    lines += ["", "## Tests", "", "| test_id | class | flake_commit_rate | mixed_commits | retry_waste_ms |",
              "|---|---|---|---|---|"]
    for _, r in result.tests.iterrows():
        rate = r["flake_commit_rate"]
        rate_s = f"{rate:.3f}" if rate is not None else "n/a"
        lines.append(f"| {r['test_id']} | {r['class']} | {rate_s} | {r['mixed_commits']} | {r['retry_waste_ms']:.0f} |")
    if result.warnings:
        lines += ["", "## Warnings"]
        lines += [f"- {w}" for w in result.warnings]
    return "\n".join(lines)
