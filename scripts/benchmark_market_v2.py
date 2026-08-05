import argparse
from concurrent.futures import ProcessPoolExecutor
from importlib import util

from kaggle_environments import make


SEEDS = (1756606199, 1644688577, 1133313804, 368630007,
         302412930, 160065511, 888866592, 756681653)
STRATEGIES = (
    "strategies/monte_carlo_candidate.py",
    "strategies/market_v2.py",
)


def load(path, name):
    spec = util.spec_from_file_location(name, path)
    module = util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.configure_strategy()
    return module


def play(job):
    path, seed, seat = job
    candidate = load(path, f"candidate_{seed}_{seat}")
    reference = load("reference/kaitofukami-v18.py", f"reference_{seed}_{seat}")
    players = [candidate.agent, reference.agent]
    if seat:
        players.reverse()
    env = make("kaggriculture", configuration={"episodeSteps": 720, "seed": seed})
    env.run(players)
    final = env.steps[-1]
    return path, seat, final[seat].reward - final[1 - seat].reward


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seeds", type=int, nargs="+", default=SEEDS)
    args = parser.parse_args()
    jobs = [(path, seed, seat) for path in STRATEGIES for seed in args.seeds for seat in (0, 1)]
    with ProcessPoolExecutor(max_workers=4) as pool:
        rows = list(pool.map(play, jobs))
    for path in STRATEGIES:
        print(path)
        for seat in (0, 1):
            margins = [margin for strategy, row_seat, margin in rows if strategy == path and row_seat == seat]
            wins = sum(margin > 0 for margin in margins)
            ties = sum(margin == 0 for margin in margins)
            print(
                f"  seat={seat} W/T/L={wins}/{ties}/{len(margins) - wins - ties} "
                f"avg_margin={sum(margins) / len(margins):+.1f}"
            )


if __name__ == "__main__":
    main()
