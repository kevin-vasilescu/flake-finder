"""Typer CLI for flake-finder."""
from pathlib import Path
from typing import List, Optional
import typer
from .config import Config
from .io import load_results, DataError
from .analysis import analyze as run_analysis
from .stats import reruns_needed, red_probability, suite_green_probability
from .sample_data import generate_sample
from .junit import ingest_junit, IngestError
from . import __version__

app = typer.Typer(help="flake-finder: find flaky tests from CI history")

@app.command()
def analyze(results_csv: str,
            as_of: Optional[str] = typer.Option(None, "--as-of"),
            window_days: int = typer.Option(30, "--window-days"),
            confirm_commits: int = typer.Option(2, "--confirm-commits"),
            confidence: float = typer.Option(0.95, "--confidence"),
            assume_retries: int = typer.Option(1, "--assume-retries"),
            branch: List[str] = typer.Option(None, "--branch"),
            fail_on_flaky: bool = typer.Option(False, "--fail-on-flaky"),
            out: Optional[str] = typer.Option(None, "--out")):
    """Analyze a results.csv file and print a report."""
    try:
        cfg = Config(as_of=None, window_days=window_days, confirm_commits=confirm_commits,
                     confidence=confidence, assume_retries=assume_retries,
                     branches=tuple(branch) if branch else ())
        df = load_results(results_csv)
        if as_of:
            from datetime import date
            cfg = Config(as_of=date.fromisoformat(as_of), window_days=window_days,
                         confirm_commits=confirm_commits, confidence=confidence,
                         assume_retries=assume_retries,
                         branches=tuple(branch) if branch else ())
        result = run_analysis(df, cfg)
        md = result.to_markdown()
        typer.echo(md)
        if out:
            Path(out).write_text(md, encoding="utf-8")
        if fail_on_flaky and (result.tests["class"] == "FLAKY").any():
            raise typer.Exit(3)
    except DataError as e:
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(1)

@app.command()
def validate(results_csv: str):
    """Validate a results.csv file."""
    try:
        load_results(results_csv)
        typer.echo("OK")
    except DataError as e:
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(1)

@app.command()
def ingest(xml_paths: List[str] = typer.Argument(...),
           meta: str = typer.Option(..., "--meta"),
           out: str = typer.Option(..., "--out"),
           max_bytes: int = typer.Option(104857600, "--max-bytes")):
    """Ingest JUnit XML files into a results.csv using a meta.csv mapping."""
    try:
        df = ingest_junit(xml_paths, meta, max_bytes)
        df.to_csv(out, index=False)
        typer.echo(f"wrote {out}")
    except (IngestError, DataError) as e:
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(1)

@app.command()
def plan(fail_rate: float = typer.Option(..., "--fail-rate"),
         confidence: float = typer.Option(0.95, "--confidence"),
         tests: int = typer.Option(1, "--tests"),
         max_retries: int = typer.Option(3, "--max-retries")):
    """Plan reruns needed and suite-green probability."""
    if not (0 < fail_rate < 1) or not (0 < confidence < 1):
        typer.echo("Error: fail-rate must be in (0, 1) and confidence in (0, 1)", err=True)
        raise typer.Exit(2)
    n = reruns_needed(fail_rate, confidence)
    typer.echo(f"reruns needed: {n}")
    for a in range(1, max_retries + 2):
        red = red_probability(fail_rate, a)
        green = suite_green_probability([fail_rate] * tests, a)
        typer.echo(f"attempts={a} red_probability={red:.6f} suite_green={green:.6f}")

@app.command()
def sample(runs: int = typer.Option(400, "--runs"),
           tests: int = typer.Option(120, "--tests"),
           seed: int = typer.Option(42, "--seed"),
           out: str = typer.Option(..., "--out")):
    """Generate deterministic synthetic results.csv."""
    p = Path(out)
    p.mkdir(parents=True, exist_ok=True)
    df = generate_sample(runs, tests, seed)
    df.to_csv(p / "results.csv", index=False)
    typer.echo(f"wrote {p / 'results.csv'}")

@app.command()
def quarantine(results_csv: str,
               out: str = typer.Option(..., "--out"),
               min_class: str = typer.Option("FLAKY", "--min-class"),
               as_of: Optional[str] = typer.Option(None, "--as-of"),
               window_days: int = typer.Option(30, "--window-days"),
               confirm_commits: int = typer.Option(2, "--confirm-commits"),
               confidence: float = typer.Option(0.95, "--confidence"),
               assume_retries: int = typer.Option(1, "--assume-retries"),
               branch: List[str] = typer.Option(None, "--branch"),
               format: str = typer.Option("txt", "--format")):
    """Write a quarantine list of flaky (or suspect) tests."""
    try:
        from datetime import date
        cfg = Config(as_of=date.fromisoformat(as_of) if as_of else None,
                     window_days=window_days, confirm_commits=confirm_commits,
                     confidence=confidence, assume_retries=assume_retries,
                     branches=tuple(branch) if branch else ())
        df = load_results(results_csv)
        result = run_analysis(df, cfg)
        q = result.quarantine(min_class=min_class)
        p = Path(out)
        if format == "json":
            import json
            records = q.to_dict(orient="records")
            p.write_text(json.dumps(records, sort_keys=True, indent=2), encoding="utf-8")
        else:
            p.write_text("\n".join(q["test_id"].tolist()) + "\n", encoding="utf-8")
        typer.echo(f"wrote {p}")
    except DataError as e:
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(1)

@app.command()
def version():
    """Print version."""
    typer.echo(f"flakefind {__version__}")

if __name__ == "__main__":
    app()
