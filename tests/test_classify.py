"""Tests for classify.py."""
from flake_finder.classify import classify, flaky_failure_rate

def test_flaky():
    assert classify(2, 5, 2) == "FLAKY"

def test_suspect():
    assert classify(1, 3, 2) == "SUSPECT"

def test_stable():
    assert classify(0, 0, 2) == "STABLE"

def test_failing():
    assert classify(0, 3, 2) == "FAILING"

def test_flaky_failure_rate():
    assert flaky_failure_rate(2, 10, 0) == 0.2
    assert flaky_failure_rate(2, 10, 10) is None
