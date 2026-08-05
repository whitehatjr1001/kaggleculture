from importlib import util

from kaggle_environments import make


OFFICIAL_LOSS_SEED = 1_756_606_199


def load(path, name):
    spec = util.spec_from_file_location(name, path)
    module = util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.configure_strategy()
    return module


def margin(strategy_path, name):
    candidate = load(strategy_path, name)
    reference = load("reference/kaitofukami-v18.py", f"{name}_reference")
    env = make(
        "kaggriculture",
        configuration={"episodeSteps": 720, "seed": OFFICIAL_LOSS_SEED},
    )
    env.run([candidate.agent, reference.agent])
    final = env.steps[-1]
    return final[0].reward - final[1].reward


def test_market_v2_improves_official_player_zero_loss():
    mc_v1 = margin("strategies/monte_carlo_candidate.py", "mc_v1")
    market_v2 = margin("strategies/market_v2.py", "market_v2")
    assert market_v2 > mc_v1, (market_v2, mc_v1)


def test_submission_matches_local_market_v2():
    local = margin("strategies/market_v2.py", "market_v2_local")
    submission = margin("submissions/market_v2/main.py", "market_v2_submission")
    assert submission == local, (submission, local)


if __name__ == "__main__":
    test_market_v2_improves_official_player_zero_loss()
    test_submission_matches_local_market_v2()
    print("ok")
