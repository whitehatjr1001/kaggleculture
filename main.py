"""Small deterministic Kaggriculture baseline.

Submission entrypoint.  It buys wheat, plants it on nearby empty tiles,
waters daily, harvests mature crops, and sells harvested wheat.
"""

def _move(pos, target):
    x, y = pos
    tx, ty = target
    if x < tx:
        return ["EAST"]
    if x > tx:
        return ["WEST"]
    if y < ty:
        return ["SOUTH"]
    if y > ty:
        return ["NORTH"]
    return None


def agent(obs):
    player = obs["player"]
    farm = obs["farms"][player]
    private = obs["private"]
    farmer = farm["farmer"]
    tiles = farm["tiles"]
    market = []

    wheat = private["shed"].get("WHEAT", 0)
    if wheat:
        market.append(["SELL", "WHEAT", wheat])
    if not private["seeds"].get("WHEAT") and farm["money"] >= 10:
        market.append(["BUY_SEED", "WHEAT", 1])

    # Work the first unlocked empty/plant tile in row-major order.
    target = None
    for y, row in enumerate(tiles):
        for x, tile in enumerate(row):
            if tile != "LOCKED" and (tile is None or isinstance(tile, dict)):
                target = (x, y)
                break
        if target:
            break

    if target is None:
        return {"farmer": ["PASS"], "hands": [], "market": market}

    move = _move(farmer, target)
    if move:
        return {"farmer": move, "hands": [], "market": market}

    tile = tiles[target[1]][target[0]]
    if tile is None and private["seeds"].get("WHEAT", 0):
        action = ["PLANT", "WHEAT"]
    elif isinstance(tile, dict) and tile.get("kind") == "PLANT":
        if not tile.get("watered_today", False):
            action = ["WATER"]
        elif obs["day"] - tile.get("planted_day", obs["day"]) >= 2:
            action = ["HARVEST"]
        else:
            action = ["PASS"]
    else:
        action = ["PASS"]

    return {"farmer": action, "hands": [], "market": market}


if __name__ == "__main__":
    from kaggle_environments import make

    env = make("kaggriculture", configuration={"episodeSteps": 24, "seed": 123})
    env.run([agent, "random"])
    print([(i, state.reward, state.status) for i, state in enumerate(env.steps[-1])])
