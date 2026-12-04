"""CSV loading and validation for results files."""
from pathlib import Path
from typing import List
import pandas as pd

REQUIRED = ["run_id", "timestamp", "commit", "test_id", "status"]
OPTIONAL = ["branch", "attempt", "duration_ms"]
VALID_STATUS = {"pass", "fail", "error", "skip"}

class DataError(Exception):
    """Raised for validation or data errors. Carries a friendly message."""

def load_results(path: str) -> pd.DataFrame:
    """Load and validate a results.csv file. Raises DataError on problems."""
    p = Path(path)
    if not p.exists():
        raise DataError(f"Input file not found: {path}")
    try:
        df = pd.read_csv(p, encoding="utf-8-sig", dtype=str, keep_default_na=False)
    except Exception as e:
        raise DataError(f"Could not read CSV: {e}")
    if df.empty:
        raise DataError("CSV file is empty")
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise DataError(f"Missing required columns: {', '.join(missing)}")
    for c in OPTIONAL:
        if c not in df.columns:
            df[c] = ""
    df["_row"] = df.index + 2
    problems: List[str] = []
    for col in ("run_id", "commit", "test_id"):
        bad = df[df[col].astype(str).str.strip() == ""]
        for _, r in bad.iterrows():
            problems.append(f"line {r['_row']}: empty {col}")
    df["status"] = df["status"].astype(str).str.strip().str.lower()
    bad_status = df[~df["status"].isin(VALID_STATUS)]
    for _, r in bad_status.iterrows():
        problems.append(f"line {r['_row']}: invalid status '{r['status']}'")
    def parse_attempt(v):
        v = str(v).strip()
        if v == "":
            return 1
        try:
            n = int(v)
            if n < 1:
                raise ValueError
            return n
        except ValueError:
            return None
    df["attempt"] = df["attempt"].apply(parse_attempt)
    bad_att = df[df["attempt"].isna()]
    for _, r in bad_att.iterrows():
        problems.append(f"line {r['_row']}: attempt must be an integer >= 1")
    def parse_dur(v):
        v = str(v).strip()
        if v == "":
            return 0.0
        try:
            f = float(v)
            if f < 0:
                return None
            return f
        except ValueError:
            return None
    df["duration_ms"] = df["duration_ms"].apply(parse_dur)
    bad_dur = df[df["duration_ms"].isna()]
    for _, r in bad_dur.iterrows():
        problems.append(f"line {r['_row']}: duration_ms must be a non-negative number")
    def parse_ts(v):
        v = str(v).strip()
        try:
            ts = pd.Timestamp(v)
            if ts.tzinfo is None:
                ts = ts.tz_localize("UTC")
            return ts.tz_convert("UTC")
        except Exception:
            return None
    df["timestamp"] = df["timestamp"].apply(parse_ts)
    bad_ts = df[df["timestamp"].isna()]
    for _, r in bad_ts.iterrows():
        problems.append(f"line {r['_row']}: unparsable timestamp '{r['timestamp']}'")
    if problems:
        raise DataError("\n".join(problems))
    for rid, g in df.groupby("run_id"):
        if g["commit"].nunique() > 1:
            raise DataError(f"run_id '{rid}' has multiple commits")
        branches = g["branch"].astype(str).str.strip()
        branches = branches[branches != ""]
        if branches.nunique() > 1:
            raise DataError(f"run_id '{rid}' has multiple non-blank branches")
    df = df[df["status"] != "skip"].copy()
    df = df.drop_duplicates(subset=["run_id", "test_id", "attempt"], keep="first")
    df["attempt"] = df["attempt"].astype(int)
    df["duration_ms"] = df["duration_ms"].astype(float)
    return df.reset_index(drop=True)
