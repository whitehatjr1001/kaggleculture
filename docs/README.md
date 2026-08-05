# Kaggriculture

This repository develops an autonomous agent for Kaggle's turn-based farming
competition. It is not a train/test prediction problem: `main.py` receives a
game observation and returns farmer, farm-hand, and market actions.

## Layout

```text
main.py                         # small deterministic baseline
submissions/mc_v1/main.py       # self-contained Monte Carlo submission
submissions/market_v2/main.py   # self-contained price-aware candidate
submissions/market_v3/main.py   # self-contained seat-0 market candidate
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
uv run python scripts/benchmark_market_v2.py
uv run python scripts/search_market_v3.py --trials 2 --seeds 1 2 3 4
kaggle competitions episodes 55248021 --format json
kaggle competitions replay EPISODE_ID -p replays/kaggle
```

Kaggle submission files must be self-contained with `main.py` at the archive
root. Local strategy wrappers that import `reference/` are for experiments only.

## Current submission

`submissions/market_v3/main.py` is the current candidate. It keeps the v18 farm
route, prioritizes SELL orders, and uses price-aware quantities. Check Kaggle
for live ratings because local wins do not directly equal Kaggle scores.
