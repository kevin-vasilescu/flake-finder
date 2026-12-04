"""Tests for attempts.py."""
import pandas as pd
from flake_finder.attempts import group_attempts, commit_outcome, CommitOutcome

def test_retried_pass():
    df = pd.DataFrame({"run_id": ["r1", "r1"], "test_id": ["t1", "t1"],
                       "attempt": [1, 2], "status": ["fail", "pass"],
                       "commit": ["k1", "k1"]})
    g = group_attempts(df)
    assert g.iloc[0]["final_status"] == "pass"
    assert g.iloc[0]["retried_pass"]

def test_commit_outcomes():
    assert commit_outcome(["pass", "pass"]) == CommitOutcome.PASS
    assert commit_outcome(["pass", "fail"]) == CommitOutcome.MIXED
    assert commit_outcome(["fail", "fail"]) == CommitOutcome.FAIL_CONFIRMED
    assert commit_outcome(["fail"]) == CommitOutcome.FAIL_SINGLE
    assert commit_outcome(["pass"]) == CommitOutcome.PASS
