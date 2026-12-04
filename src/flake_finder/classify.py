"""Test classification based on commit-level evidence."""
from typing import Optional

def classify(mixed_commits: int, failed_attempts: int, confirm_commits: int) -> str:
    """Classify a test: FLAKY, SUSPECT, STABLE, or FAILING."""
    if mixed_commits >= confirm_commits:
        return "FLAKY"
    if 1 <= mixed_commits < confirm_commits:
        return "SUSPECT"
    if failed_attempts == 0:
        return "STABLE"
    return "FAILING"

def flaky_failure_rate(failed_attempts: int, total_attempts: int,
                       confirmed_fail_attempts: int) -> Optional[float]:
    """Failure rate excluding attempts on FAIL_CONFIRMED commits."""
    denom = total_attempts - confirmed_fail_attempts
    if denom == 0:
        return None
    return failed_attempts / denom
