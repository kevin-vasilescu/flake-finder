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
```

## How it works

A test is flaky when the same test on the same commit produces both a pass and a fail. The tool finds that evidence in your CI history and computes per-test flake rates, wasted retry time, false red builds, and quarantine lists.

## License

MIT
