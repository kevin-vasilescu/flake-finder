"""CLI tests via Typer CliRunner."""
from typer.testing import CliRunner
from flake_finder.cli import app

runner = CliRunner()

def test_plan():
    r = runner.invoke(app, ["plan", "--fail-rate", "0.05", "--confidence", "0.95",
                            "--tests", "10", "--max-retries", "3"])
    assert r.exit_code == 0
    assert "59" in r.output

def test_plan_invalid():
    r = runner.invoke(app, ["plan", "--fail-rate", "0", "--confidence", "0.95"])
    assert r.exit_code == 2

def test_validate_ok():
    r = runner.invoke(app, ["validate", "tests/fixtures/small/results.csv"])
    assert r.exit_code == 0

def test_analyze():
    r = runner.invoke(app, ["analyze", "tests/fixtures/small/results.csv"])
    assert r.exit_code == 0
    assert "t1" in r.output
