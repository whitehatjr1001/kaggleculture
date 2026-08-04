# Kaggriculture lessons learned

## What the competition measures

Each agent plays a 720-turn season (24 turns per day for 30 days). The winner
is the player with more money in the bank at the end. Kaggle then updates a
matchmaking skill rating from wins, losses, and ties against submitted agents.
The local simulator's final bank is useful evidence, but it is not a Kaggle
leaderboard score.

## Engineering lessons

1. **Use a deterministic scheduler first.** Plants, animals, inventories, and
   movement have strict timing rules. A reliable rule-based scheduler is easier
   to debug than an LLM or a turn-level neural policy.
2. **Optimize complete games, not action imitation.** The downloaded v18
   notebook improved from a narrow SELL-order model by choosing complete market
   policies and evaluating full-game wins.
3. **Keep board and market decisions separate.** v18 keeps a validated farmer
   and hand route while selecting among complete market experts at day
   boundaries. Fast route switching is noise.
4. **Use both seats and fixed seeds.** A candidate can appear better because of
   deterministic seat asymmetry. Every experiment must run each seed with the
   candidate in both seats.
5. **Optimize wins before coin margin.** Kaggle ranking is driven by match
   outcomes. Final cash is the tie-break signal during local search, not the
   primary objective.
6. **Do not count inventory as final wealth.** Unsold products do not count at
   season end. Inventory value is useful only as a shaping or diagnostic signal.

## What we tested

| Experiment | Result | Decision |
| --- | --- | --- |
| Wheat-only baseline | Reliable locally, but low Kaggle rating | Keep as control |
| v18 reference | 40/53 historical replay wins; not an official score | Keep as benchmark |
| Market gate changes | Roughly neutral; 13–11 over 24 games at best | Do not use alone |
| Crop/animal mix changes | 1–7 against v18 for the tested cow/sheep swap | Discard |
| Monte Carlo sell mutation | 16–8 against v18 over seeds 1–12, both seats | Submitted as `mc_v1` |

The Monte Carlo candidate changes only two market details:

```text
distance_strength = 0.5
stay_bonus = 0.0
non-wheat SELL quantity = 1.25x reference quantity
```

The result is promising but not proof of dominance. Replay opponents are
open-loop, and Kaggle's live matchmaking population can differ.

The self-contained candidate was submitted as Kaggle submission `55248021`.
Its rating is intentionally tracked separately from the simple baseline.

## Search loop

```text
generate policy parameters
→ run complete seasons on fixed seeds
→ evaluate both seats
→ rank wins first, margin second
→ validate on unseen seeds
→ inline the winning policy into a self-contained main.py
→ submit a new Kaggle version
```

No runtime training, network access, or LLM calls belong in the submitted
agent. Training happens offline through simulator rollouts; the final file
must be a deterministic executable policy.
