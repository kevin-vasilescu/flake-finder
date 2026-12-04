"""Co-flake cluster detection."""
from typing import List, Set, Tuple
import pandas as pd
from .stats import jaccard

def cluster_pairs(flake_runs: dict, min_jaccard: float, min_shared: int) -> List[dict]:
    """Find pairs of tests that flake in overlapping runs.

    flake_runs maps test_id -> set of run_ids where the test finally failed on a MIXED commit.
    """
    tests = sorted(flake_runs)
    results = []
    for i, a in enumerate(tests):
        for b in tests[i + 1:]:
            sa, sb = flake_runs[a], flake_runs[b]
            shared = len(sa & sb)
            if shared < min_shared:
                continue
            j = jaccard(sa, sb)
            if j is None or j + 1e-9 < min_jaccard:
                continue
            results.append({"a": a, "b": b, "shared": shared, "jaccard": j})
    results.sort(key=lambda r: (-r["jaccard"], -r["shared"], r["a"], r["b"]))
    return results
