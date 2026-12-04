# flake-finder

Find flaky tests from your CI history and see what they cost: same-commit flip evidence, wasted retries, false red builds, and quarantine lists in one command.

## Install

```bash
pip install git+https://github.com/kevin-vasilescu/flake-finder.git
```

## Quickstart

```bash
flakefind sample --out ./tmp
flakefind validate ./tmp/results.csv
flakefind analyze ./tmp/results.csv
flakefind plan --fail-rate 0.05 --confidence 0.95 --tests 10
flakefind quarantine ./tmp/results.csv --out ./tmp/q.txt
flakefind ingest run1.xml run2.xml --meta meta.csv --out results.csv
```

## Commands

| Command | Purpose |
|---|---|
| `analyze` | Analyze a results.csv and print a report |
| `validate` | Validate a results.csv |
| `plan` | Plan reruns and suite-green probability |
| `sample` | Generate deterministic synthetic data |
| `quarantine` | Write a quarantine list of flaky tests |
| `ingest` | Convert JUnit XML files to results.csv |

## Exit codes

- 0: success
- 1: validation or data error
- 2: usage error
- 3: flaky tests found (only with `--fail-on-flaky`)

## How it works

A test is flaky when the same test on the same commit produces both a pass and a fail. The tool finds that evidence in your CI history and computes per-test flake rates, wasted retry time, false red builds, and quarantine lists.

## License

MIT
