from importlib import util

from kaggle_environments import make


OFFICIAL_LOSS_SEED = 1_756_606_199
WHEAT_REPLAY_SEED = 386_191_385


def load(path, name):
    spec = util.spec_from_file_location(name, path)
    module = util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.configure_strategy()
    return module


def margin(strategy_path, name, seed=OFFICIAL_LOSS_SEED, opponent_path="reference/kaitofukami-v18.py"):
    candidate = load(strategy_path, name)
    reference = load(opponent_path, f"{name}_reference")
    env = make(
        "kaggriculture",
        configuration={"episodeSteps": 720, "seed": seed},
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


def test_market_v3_improves_market_v2_on_replay_seed():
    opponent = "strategies/monte_carlo_candidate.py"
    market_v2 = margin("strategies/market_v2.py", "market_v2_replay", WHEAT_REPLAY_SEED, opponent)
    market_v3 = margin("strategies/market_v3.py", "market_v3", WHEAT_REPLAY_SEED, opponent)
    assert market_v3 > market_v2, (market_v3, market_v2)


def test_submission_matches_local_market_v3():
    local = margin("strategies/market_v3.py", "market_v3_local", WHEAT_REPLAY_SEED)
    submission = margin("submissions/market_v3/main.py", "market_v3_submission", WHEAT_REPLAY_SEED)
    assert submission == local, (submission, local)


if __name__ == "__main__":
    test_market_v2_improves_official_player_zero_loss()
    test_submission_matches_local_market_v2()
    test_market_v3_improves_market_v2_on_replay_seed()
    test_submission_matches_local_market_v3()
    print("ok")
