"""Attempt grouping and commit-outcome logic."""
from enum import Enum
from typing import List
import pandas as pd

class CommitOutcome(str, Enum):
    PASS = "PASS"
    MIXED = "MIXED"
    FAIL_CONFIRMED = "FAIL_CONFIRMED"
    FAIL_SINGLE = "FAIL_SINGLE"

def group_attempts(df: pd.DataFrame) -> pd.DataFrame:
    """For each (run_id, test_id), compute final_status and retried_pass."""
    def agg(g: pd.DataFrame) -> pd.Series:
        g = g.sort_values("attempt")
        statuses = g["status"].tolist()
        final = statuses[-1]
        retried = final == "pass" and any(s in ("fail", "error") for s in statuses[:-1])
        return pd.Series({"final_status": final, "retried_pass": retried,
                          "n_attempts": len(g)})
    return df.groupby(["run_id", "test_id"], sort=False).apply(agg, include_groups=False).reset_index()

def commit_outcome(statuses: List[str]) -> CommitOutcome:
    """Classify a (commit, test) outcome from its attempt statuses."""
    has_pass = "pass" in statuses
    has_fail = any(s in ("fail", "error") for s in statuses)
    if has_pass and has_fail:
        return CommitOutcome.MIXED
    if has_fail:
        return CommitOutcome.FAIL_CONFIRMED if len(statuses) >= 2 else CommitOutcome.FAIL_SINGLE
    return CommitOutcome.PASS

def commit_outcomes(attempts_df: pd.DataFrame) -> pd.DataFrame:
    """Group attempts by (commit, test) and compute the outcome."""
    def agg(g: pd.DataFrame) -> pd.Series:
        statuses = g["status"].tolist()
        outcome = commit_outcome(statuses)
        return pd.Series({"t": len(statuses), "has_pass": "pass" in statuses,
                          "has_fail": any(s in ("fail", "error") for s in statuses),
                          "outcome": outcome.value})
    return attempts_df.groupby(["commit", "test_id"], sort=False).apply(agg, include_groups=False).reset_index()
