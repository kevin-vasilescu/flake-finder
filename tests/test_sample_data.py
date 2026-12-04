"""Tests for sample_data determinism."""
from flake_finder.sample_data import generate_sample

def test_deterministic():
    a = generate_sample(50, 20, 42)
    b = generate_sample(50, 20, 42)
    assert a.equals(b)
