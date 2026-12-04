"""End-to-end tests against the hand-calculated small fixture."""
from flake_finder.io import load_results
from flake_finder.analysis import analyze
from flake_finder.config import Config
from datetime import date

def test_small_fixture():
    df = load_results("tests/fixtures/small/results.csv")
    result = analyze(df, Config())
    t = result.tests.set_index("test_id")
    assert t.loc["t1", "class"] == "FLAKY"
    assert t.loc["t1", "flake_commit_rate"] == 0.5
    assert t.loc["t2", "class"] == "STABLE"
    assert t.loc["t3", "class"] == "FAILING"
    assert t.loc["t4", "class"] == "SUSPECT"
    k = result.kpis()
    assert k["runs"] == 9
    assert k["red_runs"] == 5
    assert k["flake_red_runs"] == 1
    assert abs(k["flake_red_share"] - 0.2) < 1e-9
    q = result.quarantine()
    assert list(q["test_id"]) == ["t1"]

def test_window_filter():
    df = load_results("tests/fixtures/small/results.csv")
    result = analyze(df, Config(as_of=date(2025, 6, 20), window_days=10))
    t = result.tests.set_index("test_id")
    assert t.loc["t1", "class"] == "STABLE"
    assert t.loc["t4", "class"] == "SUSPECT"
