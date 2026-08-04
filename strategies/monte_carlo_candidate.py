"""Best local Monte Carlo candidate, wrapped around the v18 policy.

Mutation found by scripts/monte_carlo_search.py:
  distance_strength=0.5, stay_bonus=0.0, non-wheat sell quantity=1.25x

This is a local experiment.  It intentionally imports the reference policy;
submission packaging must inline the reference before upload.
"""

from __future__ import annotations

import copy
import importlib.util
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "reference" / "kaitofukami-v18.py"
SPEC = importlib.util.spec_from_file_location("kaggriculture_v18_mc", REFERENCE)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError(f"cannot load {REFERENCE}")
V18 = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(V18)


SELL_SCALE = 1.25


def agent(obs):
    V18._V18_RUNTIME["distance_strength"] = 0.5
    V18._V18_RUNTIME["stay_bonus"] = 0.0
    action = copy.deepcopy(V18.agent(obs))
    for order in action.get("market", []):
        if len(order) >= 3 and order[0] == "SELL" and order[1] != "WHEAT":
            order[2] = max(1, round(order[2] * SELL_SCALE))
    return action


def configure_strategy(overrides=None):
    V18.configure_strategy(overrides)
    V18._V18_RUNTIME["distance_strength"] = 0.5
    V18._V18_RUNTIME["stay_bonus"] = 0.0

