from kaggle_environments import make

from main import agent


def test_agent_completes_short_episode():
    env = make("kaggriculture", configuration={"episodeSteps": 24, "seed": 123}, debug=True)
    env.run([agent, "random"])
    assert all(state.status == "DONE" for state in env.steps[-1])


if __name__ == "__main__":
    test_agent_completes_short_episode()
    print("ok")
