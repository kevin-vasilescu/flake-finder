"""Tests for clusters and junit ingest."""
from flake_finder.clusters import cluster_pairs
from flake_finder.junit import ingest_junit, IngestError
import pytest

def test_cluster_pairs():
    fr = {"a": {"r1", "r2", "r3", "r4"}, "b": {"r2", "r3", "r4", "r5", "r6"}}
    pairs = cluster_pairs(fr, 0.5, 3)
    assert len(pairs) == 1
    assert pairs[0]["shared"] == 3
    assert abs(pairs[0]["jaccard"] - 0.5) < 1e-9

def test_cluster_no_match():
    fr = {"a": {"r1", "r2", "r3", "r4"}, "b": {"r2", "r3", "r5"}}
    assert cluster_pairs(fr, 0.5, 3) == []

def test_junit_doctype_rejected(tmp_path):
    p = tmp_path / "bad.xml"
    p.write_bytes(b"<!DOCTYPE foo [<!ENTITY x 'y'>]>")
    meta = tmp_path / "meta.csv"
    meta.write_text("file,commit,timestamp,branch\nbad.xml,abc,2025-06-02T10:00:00Z,main\n")
    with pytest.raises(IngestError):
        ingest_junit([str(p)], str(meta))
