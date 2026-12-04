"""Tests for stats.py against hand-calculated worked examples."""
from datetime import date
import pytest
from flake_finder.stats import (wilson_interval, reruns_needed, red_probability,
                                suite_green_probability, jaccard, week_start, z_for)

def test_wilson_2_of_10():
    z = z_for(0.95)
    lo, hi = wilson_interval(2, 10, z)
    assert abs(lo - 0.057) < 0.001
    assert abs(hi - 0.510) < 0.001

def test_wilson_2_of_4():
    z = z_for(0.95)
    lo, hi = wilson_interval(2, 4, z)
    assert abs(lo - 0.150) < 0.001
    assert abs(hi - 0.850) < 0.001

def test_wilson_1_of_4():
    z = z_for(0.95)
    lo, hi = wilson_interval(1, 4, z)
    assert abs(lo - 0.046) < 0.001
    assert abs(hi - 0.699) < 0.001

def test_wilson_0_of_4():
    z = z_for(0.95)
    lo, hi = wilson_interval(0, 4, z)
    assert lo == 0.0
    assert abs(hi - 0.490) < 0.001

def test_wilson_n_zero():
    assert wilson_interval(0, 0, 1.96) is None

def test_reruns_needed_examples():
    assert reruns_needed(0.05, 0.95) == 59
    assert reruns_needed(0.10, 0.95) == 29
    assert reruns_needed(0.01, 0.99) == 459
    assert reruns_needed(0.20, 0.95) == 14
    assert reruns_needed(0.5, 0.95) == 5
    assert reruns_needed(0.5, 0.75) == 2
    assert reruns_needed(0.5, 0.875) == 3

def test_red_probability():
    assert red_probability(0.05, 1) == 0.05
    assert red_probability(0.05, 2) == pytest.approx(0.0025)
    assert red_probability(0.05, 3) == pytest.approx(0.000125)
    assert red_probability(0.05, 4) == pytest.approx(0.00000625)

def test_suite_green():
    rates = [0.05] * 10
    assert abs(suite_green_probability(rates, 1) - 0.598737) < 0.0001
    assert abs(suite_green_probability(rates, 2) - 0.975279) < 0.0001
    assert abs(suite_green_probability(rates, 3) - 0.998751) < 0.0001
    assert abs(suite_green_probability(rates, 4) - 0.999938) < 0.0001

def test_jaccard():
    a = {"r1", "r2", "r3", "r4"}
    b = {"r2", "r3", "r4", "r5", "r6"}
    assert abs(jaccard(a, b) - 0.5) < 1e-9
    assert jaccard(set(), set()) is None

def test_week_start():
    assert week_start(date(2025, 6, 15)) == date(2025, 6, 9)
    assert week_start(date(2025, 6, 16)) == date(2025, 6, 16)
    assert week_start(date(2025, 6, 30)) == date(2025, 6, 30)
