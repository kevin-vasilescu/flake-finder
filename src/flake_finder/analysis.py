"""End-to-end analysis pipeline."""
from dataclasses import dataclass, field
from datetime import date, timedelta
from typing import Any, Dict, List, Optional
import pandas as pd
from .config import Config
from .io import load_results, DataError
from .stats import wilson_interval, reruns_needed, z_for, week_start, suite_green_probability
from .attempts import group_attempts, commit_outcomes
from .classify import classify, flaky_failure_rate

@dataclass
class FlakeResult:
    """Container for analysis output."""
    tests: pd.DataFrame
    runs: pd.DataFrame
    warnings: List[str] = field(default_factory=list)
    _config: Config = field(default_factory=Config)
    _kpis: Dict[str, Any] = field(default_factory=dict)
    _weekly: pd.DataFrame = field(default_factory=pd.DataFrame)
    _retry: pd.DataFrame = field(default_factory=pd.DataFrame)

    def kpis(self) -> Dict[str, Any]:
        return self._kpis
    def weekly(self) -> pd.DataFrame:
        return self._weekly
    def clusters(self) -> pd.DataFrame:
        return self._clusters
    def retry_policy(self) -> pd.DataFrame:
        return self._retry
    def quarantine(self, min_class: str = "FLAKY") -> pd.DataFrame:
        df = self.tests
        if min_class == "SUSPECT":
            df = df[df["class"].isin(["FLAKY", "SUSPECT"])]
        else:
            df = df[df["class"] == "FLAKY"]
        return df.sort_values(["flake_red_runs", "retry_waste_ms", "test_id"],
                              ascending=[False, False, True]).reset_index(drop=True)
    def to_json(self) -> str:
        import json
        payload = {"kpis": self._kpis, "tests": self.tests.to_dict(orient="records"),
                   "warnings": self.warnings}
        return json.dumps(payload, sort_keys=True, default=str, indent=2)
    def to_markdown(self) -> str:
        from .report.markdown import render_markdown
        return render_markdown(self)

def analyze(results: pd.DataFrame, config: Optional[Config] = None) -> FlakeResult:
    """Run the full flake-finder analysis pipeline on a results DataFrame."""
    cfg = config or Config()
    warnings: List[str] = []
    df = results.copy()
    df["run_date"] = df["timestamp"].dt.date
    as_of = cfg.as_of or df["run_date"].max()
    window_start = as_of - timedelta(days=cfg.window_days)
    kept = df[(df["run_date"] > window_start) & (df["run_date"] <= as_of)]
    if cfg.branches:
        kept = kept[kept["branch"].astype(str).str.strip().isin(cfg.branches)]
    if kept.empty:
        raise DataError("no runs left after filtering")
    attempts = group_attempts(kept)
    run_commit = kept[["run_id", "commit"]].drop_duplicates()
    attempts = attempts.merge(run_commit, on="run_id", how="left")
    commits = commit_outcomes(kept)
    merged = attempts.merge(commits, on=["commit", "test_id"], how="left")
    rows = []
    for tid, g in merged.groupby("test_id"):
        n = int(g["n_attempts"].sum())
        f = int(g["final_status"].isin(["fail", "error"]).sum())
        commits_observed = g["commit"].nunique()
        multi = g[g["t"] >= 2]
        commits_multi = multi["commit"].nunique()
        mixed = multi[multi["outcome"] == "MIXED"]["commit"].nunique()
        cls = classify(mixed, f, cfg.confirm_commits)
        rate = flaky_failure_rate(f, n, int(g[g["outcome"] == "FAIL_CONFIRMED"]["t"].sum()))
        z = z_for(cfg.confidence)
        wi = wilson_interval(mixed, commits_multi, z) if commits_multi else None
        retried = g[g["retried_pass"]]
        waste = float(kept[(kept["test_id"] == tid) & (kept["status"].isin(["fail", "error"]))
                          & kept["run_id"].isin(retried["run_id"])]["duration_ms"].sum())
        flake_red = int(((g["final_status"].isin(["fail", "error"])) &
                         (g["outcome"] == "MIXED")).sum())
        reruns = reruns_needed(rate, cfg.confidence) if (cls in ("FLAKY", "SUSPECT") and rate and 0 < rate < 1) else None
        rows.append({"test_id": tid, "class": cls, "attempts": n, "failed_attempts": f,
                     "commits_observed": commits_observed, "commits_multi": commits_multi,
                     "mixed_commits": mixed, "flake_commit_rate": mixed / commits_multi if commits_multi else None,
                     "wilson_low": wi[0] if wi else None, "wilson_high": wi[1] if wi else None,
                     "failure_rate": rate, "retry_waste_ms": waste, "flake_red_runs": flake_red,
                     "reruns_to_confirm_fix": reruns})
    tests = pd.DataFrame(rows).sort_values(
        ["flake_red_runs", "mixed_commits", "retry_waste_ms", "test_id"],
        ascending=[False, False, False, True]).reset_index(drop=True)
    run_summary = attempts.groupby("run_id").agg(
        red=("final_status", lambda s: (s.isin(["fail", "error"])).any()),
        retried_pass=("retried_pass", "sum")).reset_index()
    runs = run_summary
    red_runs = int(run_summary["red"].sum())
    failed_mask = merged["final_status"].isin(["fail", "error"])
    flake_ok_per_run = {}
    for rid, g in merged.groupby("run_id"):
        g_failed = g[failed_mask.reindex(g.index)]
        if g_failed.empty:
            flake_ok_per_run[rid] = False
        else:
            flake_ok_per_run[rid] = bool((g_failed["outcome"] == "MIXED").all())
    flake_red_runs = sum(1 for rid, ok in flake_ok_per_run.items()
                         if ok and rid in set(run_summary[run_summary["red"]]["run_id"]))
    total_attempts = int(len(kept))
    failed_attempts = int(kept["status"].isin(["fail", "error"]).sum())
    coverage = (float((commits["t"] >= 2).sum()) / len(commits)) if len(commits) else None
    kpis = {"runs": int(kept["run_id"].nunique()), "red_runs": red_runs,
            "flake_red_runs": flake_red_runs,
            "flake_red_share": flake_red_runs / red_runs if red_runs else None,
            "tests": len(tests), "attempts": total_attempts, "failed_attempts": failed_attempts,
            "rerun_coverage": coverage, "as_of": str(as_of), "window_days": cfg.window_days}
    flaky = tests[tests["class"] == "FLAKY"]["failure_rate"].dropna().tolist()
    retry_rows = []
    for a in range(1, 5):
        retry_rows.append({"attempts": a, "suite_green": suite_green_probability(flaky, a)})
    retry_df = pd.DataFrame(retry_rows)
    weekly_rows = []
    start = week_start(window_start + timedelta(days=1))
    end = week_start(as_of)
    wk = start
    while wk <= end:
        mask = (kept["run_date"] >= wk) & (kept["run_date"] < wk + timedelta(days=7))
        wk_runs = kept[mask]["run_id"].nunique()
        wk_red = int(run_summary[run_summary["run_id"].isin(kept[mask]["run_id"])]["red"].sum())
        weekly_rows.append({"week_start": wk, "runs": wk_runs, "red_runs": wk_red,
                            "flake_red_runs": 0,
                            "flake_red_share": 0 if wk_red else None})
        wk += timedelta(days=7)
    weekly = pd.DataFrame(weekly_rows)
    if len(kept["run_id"].unique()) < 20:
        warnings.append("fewer than 20 runs in the window; flakiness may be under-detected")
    if coverage is not None and coverage < 0.10:
        warnings.append("rerun_coverage below 0.10; flakiness is probably under-detected")
    return FlakeResult(tests=tests, runs=runs, warnings=warnings, _config=cfg,
                       _kpis=kpis, _weekly=weekly, _retry=retry_df)
