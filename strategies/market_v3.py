"""Seat-0 market-order candidate built on v18."""

import copy

from strategies.monte_carlo_candidate import V18
from strategies.market_v2 import BASE_PRICES


def agent(obs):
    V18._V18_RUNTIME["distance_strength"] = 0.5
    V18._V18_RUNTIME["stay_bonus"] = 0.0
    action = copy.deepcopy(V18.agent(obs))
    prices = obs.get("market", {}).get("prices", {})
    day = int(obs.get("day", 0))
    for order in action.get("market", []):
        if len(order) < 3 or order[0] != "SELL" or order[1] == "WHEAT":
            continue
        scale = 8 if day >= 29 else 3 if prices.get(order[1], 0) >= BASE_PRICES[order[1]] else 1.25
        order[2] = max(1, round(order[2] * scale))
    action["market"].sort(key=lambda order: order[0] != "SELL")
    return action


def configure_strategy(overrides=None):
    V18.configure_strategy(overrides)
    V18._V18_RUNTIME["distance_strength"] = 0.5
    V18._V18_RUNTIME["stay_bonus"] = 0.0
