"""Safe JUnit XML ingestion."""
from pathlib import Path
from typing import List, Tuple
import xml.etree.ElementTree as ET
import pandas as pd

class IngestError(Exception):
    """Raised for JUnit ingest problems."""

def _scan_safe(path: Path, max_bytes: int) -> None:
    """Reject DOCTYPE/ENTITY declarations and oversized files before parsing."""
    data = path.read_bytes()
    if len(data) > max_bytes:
        raise IngestError(f"{path.name} exceeds --max-bytes ({max_bytes})")
    lower = data.lower()
    if b"<!doctype" in lower or b"<!entity" in lower:
        raise IngestError(f"{path.name} contains a DOCTYPE or ENTITY declaration")

def _collect_xml(paths: List[str]) -> List[Path]:
    """Expand files and directories into a sorted list of .xml files."""
    out: List[Path] = []
    for p in paths:
        path = Path(p)
        if path.is_dir():
            out.extend(sorted(path.rglob("*.xml")))
        else:
            out.append(path)
    return sorted(out, key=lambda x: x.name)

def ingest_junit(paths: List[str], meta_path: str, max_bytes: int = 104857600) -> pd.DataFrame:
    """Ingest JUnit XML files into a results DataFrame using a meta.csv mapping."""
    meta = pd.read_csv(meta_path, dtype=str, keep_default_na=False)
    meta_by_file = {row["file"]: row for _, row in meta.iterrows()}
    xml_files = _collect_xml(paths)
    rows = []
    seen = set()
    for xf in xml_files:
        base = xf.name
        if base in seen:
            raise IngestError(f"duplicate basename: {base}")
        seen.add(base)
        if base not in meta_by_file:
            raise IngestError(f"file missing from meta: {base}")
        m = meta_by_file[base]
        _scan_safe(xf, max_bytes)
        run_id = xf.stem
        attempt_counter: dict = {}
        try:
            for event, elem in ET.iterparse(str(xf), events=("end",)):
                if elem.tag == "testcase":
                    classname = elem.get("classname", "") or ""
                    name = elem.get("name", "") or ""
                    test_id = f"{classname}::{name}" if classname else name
                    prior = sum(1 for child in elem if child.tag in
                                ("flakyFailure", "flakyError", "rerunFailure", "rerunError"))
                    skipped = any(child.tag == "skipped" for child in elem)
                    failed = any(child.tag in ("failure", "error") for child in elem)
                    time_attr = elem.get("time", "")
                    try:
                        dur = round(float(time_attr) * 1000) if time_attr else ""
                    except ValueError:
                        dur = ""
                    if skipped:
                        rows.append([run_id, m["timestamp"], m["commit"], m.get("branch", ""),
                                     test_id, "skip", 1, dur])
                    else:
                        for _ in range(prior):
                            attempt_counter[test_id] = attempt_counter.get(test_id, 0) + 1
                            rows.append([run_id, m["timestamp"], m["commit"], m.get("branch", ""),
                                         test_id, "fail", attempt_counter[test_id], ""])
                        attempt_counter[test_id] = attempt_counter.get(test_id, 0) + 1
                        rows.append([run_id, m["timestamp"], m["commit"], m.get("branch", ""),
                                     test_id, "fail" if failed else "pass", attempt_counter[test_id], dur])
                    elem.clear()
        except ET.ParseError as e:
            raise IngestError(f"malformed XML in {base}: {e}")
    df = pd.DataFrame(rows, columns=["run_id", "timestamp", "commit", "branch",
                                      "test_id", "status", "attempt", "duration_ms"])
    return df.sort_values(["timestamp", "run_id", "test_id", "attempt"]).reset_index(drop=True)
