"""flake-finder: find flaky tests from CI history."""
from .config import Config
from .io import load_results
from .stats import (wilson_interval, reruns_needed, red_probability,
                    suite_green_probability, jaccard, week_start)
from .classify import classify
from .analysis import analyze, FlakeResult
from .junit import ingest_junit, IngestError
from .clusters import cluster_pairs

__version__ = "0.1.0"
__all__ = ["Config", "load_results", "analyze", "FlakeResult", "wilson_interval",
           "reruns_needed", "red_probability", "suite_green_probability",
           "jaccard", "week_start", "classify", "ingest_junit", "IngestError",
           "cluster_pairs"]
