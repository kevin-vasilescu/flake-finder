"""Deterministic synthetic sample data generator."""
import random
import pandas as pd
from datetime import datetime, timedelta, timezone

def generate_sample(n_runs: int = 400, n_tests: int = 120, seed: int = 42) -> pd.DataFrame:
    """Generate a deterministic synthetic results.csv DataFrame."""
    rng = random.Random(seed)
    rows = []
    modules = ["auth", "billing", "search", "users", "reports"]
    test_names = [f"{m}::test_{i}" for m in modules for i in range(n_tests // len(modules) + 1)][:n_tests]
    flaky_idx = {0, 5, 12, 30, 55, 80}
    start = datetime(2025, 5, 16, tzinfo=timezone.utc)
    for r in range(n_runs):
        ts = start + timedelta(hours=r * 3)
        commit = f"c{r // 2:04d}"
        branch = "main" if r % 3 != 0 else "feature/x"
        for i, t in enumerate(test_names):
            status = "pass"
            attempt = 1
            if i in flaky_idx and rng.random() < 0.15:
                status = "fail"
                rows.append([f"r{r}", ts.isoformat(), commit, branch, t, "fail", 1, 100])
                attempt = 2
                status = "pass" if rng.random() < 0.6 else "fail"
            elif i == 100 and 20 < r < 40:
                status = "fail"
            elif rng.random() < 0.02:
                status = "skip"
            rows.append([f"r{r}", ts.isoformat(), commit, branch, t, status, attempt, 150])
    return pd.DataFrame(rows, columns=["run_id", "timestamp", "commit", "branch",
                                        "test_id", "status", "attempt", "duration_ms"])
