"""Price-aware market candidate built on the v18 policy."""

import copy

from strategies.monte_carlo_candidate import V18


BASE_PRICES = {
    "CARROT": 35,
    "TOMATO": 60,
    "STRAWBERRY": 120,
    "MELON": 250,
    "EGG": 50,
    "MILK": 160,
    "WOOL": 200,
    "FERTILIZER": 100,
}


def agent(obs):
    V18._V18_RUNTIME["distance_strength"] = 0.5
    V18._V18_RUNTIME["stay_bonus"] = 0.0
    action = copy.deepcopy(V18.agent(obs))
    prices = obs.get("market", {}).get("prices", {})
    final_day = int(obs.get("day", 0)) >= 29
    for order in action.get("market", []):
        if len(order) < 3 or order[0] != "SELL" or order[1] == "WHEAT":
            continue
        scale = 4.0 if final_day else 2.0 if prices.get(order[1], 0) >= BASE_PRICES[order[1]] else 1.0
        order[2] = max(1, round(order[2] * scale))
    return action


def configure_strategy(overrides=None):
    V18.configure_strategy(overrides)
    V18._V18_RUNTIME["distance_strength"] = 0.5
    V18._V18_RUNTIME["stay_bonus"] = 0.0
