"""Configuration for flake-finder analysis."""
from dataclasses import dataclass
from datetime import date
from typing import Optional, Tuple

@dataclass(frozen=True)
class Config:
    """Analysis configuration. All thresholds use a 1e-9 comparison tolerance."""
    as_of: Optional[date] = None
    window_days: int = 30
    confirm_commits: int = 2
    confidence: float = 0.95
    assume_retries: int = 1
    branches: Tuple[str, ...] = ()
    cluster_min_jaccard: float = 0.5
    cluster_min_shared: int = 3
    top: int = 20

    def __post_init__(self) -> None:
        if self.window_days < 1:
            raise ValueError("window_days must be >= 1")
        if self.confirm_commits < 1:
            raise ValueError("confirm_commits must be >= 1")
        if not (0 < self.confidence < 1):
            raise ValueError("confidence must be in (0, 1)")
        if self.assume_retries < 0:
            raise ValueError("assume_retries must be >= 0")
        if not (0 < self.cluster_min_jaccard <= 1):
            raise ValueError("cluster_min_jaccard must be in (0, 1]")
        if self.cluster_min_shared < 1:
            raise ValueError("cluster_min_shared must be >= 1")
        if self.top < 1:
            raise ValueError("top must be >= 1")
