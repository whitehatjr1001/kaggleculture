"""Small black-box search over v18 policy mutations.

This searches complete-game policies, not per-turn labels.  The objective is
lexicographic: maximize wins against v18, then average final-bank margin.
"""

from __future__ import annotations

import argparse
import copy
import importlib.util
import json
import random
from pathlib import Path

from kaggle_environments import make


ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "reference" / "kaitofukami-v18.py"


def load_reference(name: str):
    spec = importlib.util.spec_from_file_location(name, REFERENCE)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {REFERENCE}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def mutate_action(action, params):
    action = copy.deepcopy(action)
    scale = params["sell_scale"]
    for order in action.get("market", []):
        if len(order) >= 3 and order[0] == "SELL" and order[1] != "WHEAT":
            order[2] = max(1, round(order[2] * scale))
    return action


def candidate_agent(v18, params):
    original = v18.agent

    def action(obs):
        # The board route stays untouched; only market selection and quantities
        # are searched.  This keeps each trial interpretable.
        v18._V18_RUNTIME["distance_strength"] = params["distance_strength"]
        v18._V18_RUNTIME["stay_bonus"] = params["stay_bonus"]
        return mutate_action(original(obs), params)

    return action


def play(params, seed, seat):
    candidate = load_reference(f"candidate_{seed}_{seat}")
    opponent = load_reference(f"opponent_{seed}_{seat}")
    candidate.configure_strategy()
    opponent.configure_strategy()
    players = [candidate_agent(candidate, params), opponent.agent]
    if seat == 1:
        players.reverse()
    env = make("kaggriculture", configuration={"episodeSteps": 720, "seed": seed})
    env.run(players)
    final = env.steps[-1]
    candidate_bank = float(final[seat].reward)
    opponent_bank = float(final[1 - seat].reward)
    return candidate_bank, opponent_bank


def evaluate(params, seeds):
    rows = [play(params, seed, seat) for seed in seeds for seat in (0, 1)]
    wins = sum(a > b for a, b in rows)
    ties = sum(a == b for a, b in rows)
    losses = len(rows) - wins - ties
    margin = sum(a - b for a, b in rows) / len(rows)
    fitness = wins * 1_000_000 + margin
    return {
        **params,
        "wins": wins,
        "ties": ties,
        "losses": losses,
        "avg_margin": round(margin, 1),
        "fitness": round(fitness, 1),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--trials", type=int, default=6)
    parser.add_argument("--seeds", type=int, nargs="+", default=[1, 2])
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()

    rng = random.Random(args.seed)
    candidates = [
        {"distance_strength": 0.5, "stay_bonus": 0.5, "sell_scale": 1.0}
    ]
    for _ in range(max(0, args.trials - 1)):
        candidates.append(
            {
                "distance_strength": rng.choice([0.0, 0.5, 1.0]),
                "stay_bonus": rng.choice([0.0, 0.5, 1.0]),
                "sell_scale": rng.choice([0.5, 0.75, 1.0, 1.25, 1.5]),
            }
        )

    results = []
    for i, params in enumerate(candidates, 1):
        result = evaluate(params, args.seeds)
        results.append(result)
        print(f"trial {i}/{len(candidates)}: {json.dumps(result, sort_keys=True)}", flush=True)

    best = max(results, key=lambda row: (row["wins"], row["avg_margin"]))
    print("best:", json.dumps(best, sort_keys=True))
    (ROOT / "replays" / "monte_carlo_best.json").write_text(json.dumps(best, indent=2) + "\n")


if __name__ == "__main__":
    main()
