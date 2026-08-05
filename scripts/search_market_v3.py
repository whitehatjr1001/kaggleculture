import argparse
import copy
import importlib.util
import random
from concurrent.futures import ProcessPoolExecutor

from kaggle_environments import make


BASE = "reference/kaitofukami-v18.py"
OPPONENTS = ("submissions/mc_v1/main.py", "submissions/market_v2/main.py")
BASE_PRICES = {
    "CARROT": 35, "TOMATO": 60, "STRAWBERRY": 120, "MELON": 250,
    "EGG": 50, "MILK": 160, "WOOL": 200, "FERTILIZER": 100,
}


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.configure_strategy()
    return module


def play(job):
    trial, params, opponent_path, seed = job
    candidate = load(BASE, f"candidate_{trial}_{seed}")
    opponent = load(opponent_path, f"opponent_{trial}_{seed}")
    candidate._V18_RUNTIME["distance_strength"] = 0.5
    candidate._V18_RUNTIME["stay_bonus"] = 0.0
    original = candidate.agent

    def agent(obs):
        action = copy.deepcopy(original(obs))
        prices = obs.get("market", {}).get("prices", {})
        day = int(obs.get("day", 0))
        for order in action.get("market", []):
            if len(order) < 3 or order[0] != "SELL" or order[1] == "WHEAT":
                continue
            scale = (
                params["final_scale"] if day >= 29
                else params["high_scale"] if prices.get(order[1], 0) >= BASE_PRICES[order[1]]
                else params["low_scale"]
            )
            order[2] = max(1, round(order[2] * scale))
        if params["sell_first"]:
            action["market"].sort(key=lambda order: order[0] != "SELL")
        return action

    env = make("kaggriculture", configuration={"episodeSteps": 720, "seed": seed})
    env.run([agent, opponent.agent])
    final = env.steps[-1]
    return trial, final[0].reward - final[1].reward


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--trials", type=int, default=24)
    parser.add_argument("--seeds", type=int, nargs="+", default=[386191385, 1756606199])
    parser.add_argument("--search-seed", type=int, default=7)
    args = parser.parse_args()
    rng = random.Random(args.search_seed)
    candidates = [
        {"low_scale": 1, "high_scale": 2, "final_scale": 4, "sell_first": False},
        {"low_scale": 1.25, "high_scale": 3, "final_scale": 8, "sell_first": True},
    ][:args.trials]
    for _ in range(args.trials - len(candidates)):
        candidates.append({
            "low_scale": rng.choice([0.75, 1, 1.25]),
            "high_scale": rng.choice([1, 1.25, 1.5, 2, 3]),
            "final_scale": rng.choice([1, 2, 4, 8]),
            "sell_first": rng.choice([False, True]),
        })
    jobs = [
        (trial, params, opponent, seed)
        for trial, params in enumerate(candidates)
        for opponent in OPPONENTS
        for seed in args.seeds
    ]
    with ProcessPoolExecutor(max_workers=4) as pool:
        rows = list(pool.map(play, jobs))
    results = []
    for trial, params in enumerate(candidates):
        margins = [margin for row_trial, margin in rows if row_trial == trial]
        result = {**params, "wins": sum(m > 0 for m in margins),
                  "avg_margin": round(sum(margins) / len(margins), 1), "worst_margin": min(margins)}
        results.append(result)
        print(trial, result)
    print("best", max(results, key=lambda row: (row["wins"], row["avg_margin"], row["worst_margin"])))


if __name__ == "__main__":
    main()
