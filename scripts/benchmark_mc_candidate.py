from importlib import util

from kaggle_environments import make


def load(path, name):
    spec = util.spec_from_file_location(name, path)
    module = util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


candidate = load("strategies/monte_carlo_candidate.py", "mc_candidate")
rows = []
for seed in range(1, 13):
    for seat in (0, 1):
        v18 = load("reference/kaitofukami-v18.py", f"v18_{seed}_{seat}")
        candidate.configure_strategy()
        v18.configure_strategy()
        players = [candidate.agent, v18.agent]
        if seat == 1:
            players.reverse()
        env = make("kaggriculture", configuration={"episodeSteps": 720, "seed": seed})
        env.run(players)
        final = env.steps[-1]
        rows.append((final[seat].reward, final[1 - seat].reward))

wins = sum(a > b for a, b in rows)
ties = sum(a == b for a, b in rows)
print(
    f"games={len(rows)} wins={wins} ties={ties} losses={len(rows)-wins-ties} "
    f"candidate_avg={sum(a for a, _ in rows)/len(rows):.1f} "
    f"v18_avg={sum(b for _, b in rows)/len(rows):.1f}"
)
