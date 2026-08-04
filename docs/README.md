# Kaggriculture

This repository develops an autonomous agent for Kaggle's turn-based farming
competition. It is not a train/test prediction problem: `main.py` receives a
game observation and returns farmer, farm-hand, and market actions.

## Layout

```text
main.py                         # small deterministic baseline
submissions/mc_v1/main.py       # self-contained Monte Carlo submission
reference/                      # downloaded v18 notebook and agent
strategies/                     # local, importable policy experiments
scripts/                        # benchmarks and policy search
tests/                          # simulator smoke tests
replays/                        # small search-result artifacts
docs/                           # durable notes and experiment lessons
```

## Local commands

```bash
uv sync
uv run python tests/test_local_game.py
uv run python scripts/monte_carlo_search.py --trials 6 --seeds 1 2 3 4
```

Kaggle submission files must be self-contained with `main.py` at the archive
root. Local strategy wrappers that import `reference/` are for experiments only.

## Current submission

`submissions/mc_v1/main.py` is the submitted Monte Carlo candidate. It keeps the
reference v18 route and sells non-wheat products at 1.25 times the scheduled
quantity. Check Kaggle for the current rating; local wins do not directly equal
the Kaggle skill score.

