"""Tests for io.py validation."""
import pytest
from flake_finder.io import load_results, DataError

def test_missing_file():
    with pytest.raises(DataError):
        load_results("nonexistent.csv")

def test_valid_load():
    df = load_results("tests/fixtures/small/results.csv")
    assert len(df) == 37
