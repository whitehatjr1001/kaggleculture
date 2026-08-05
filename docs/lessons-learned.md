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
4. **Report seats separately.** A candidate can appear better when results from
   both seats are averaged. The eight recent episodes inspected placed our agent
   in player 0 five times and player 1 three times. Validate both and preserve
   the seat split instead of reporting only a combined total.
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
| Monte Carlo sell mutation | 16–8 against v18 over seeds 1–12 with both seats aggregated | Submitted as `mc_v1`; opponent pool was too narrow |
| Price-aware market v2 | Same wins as `mc_v1`, better average margins on official and held-out seeds | Packaged for submission |

The Monte Carlo candidate changes only two market details:

```text
distance_strength = 0.5
stay_bonus = 0.0
non-wheat SELL quantity = 1.25x reference quantity
```

The local result measured exploitation of one v18 reference. It did not measure
robustness against the stronger market variants in Kaggle matchmaking.

The self-contained candidate was submitted as Kaggle submission `55248021`.
Its rating is intentionally tracked separately from the simple baseline.

## `mc_v1` replay diagnosis

`mc_v1` is v18 with every non-wheat SELL quantity multiplied by 1.25. Official
replays show that the remaining performance gap is primarily in market policy,
not the farmer route or crop schedule.

- In episode `90043599` (seed `1756606199`) against `GzmCR632`, the agents used
  identical farmer and farm-hand actions and identical market-order types. All
  195 action differences were SELL quantities. `mc_v1` lost by 849 coins.
- Replaying that exact seed locally reproduces the result: `mc_v1` in player 0
  loses to v18 by 850 coins. Plain v18 loses by 900, so the 1.25 multiplier
  improves this counterfactual by 50 coins but does not overcome the seat/state
  disadvantage.
- Episode `90088606` also had identical unit routes and nearly identical market
  structure; `mc_v1` lost by 1,845 coins.
- The eight recent official episodes inspected used both seats: five in player
  0 and three in player 1. All eight were losses in that snapshot.

The fixed multiplier can improve results against plain v18, but it cannot react
to shared inventory, nonlinear prices, or stronger opponent market policies.
The main evaluation mistake was tuning against only one opponent and summarizing
the seat results too aggressively.

Future candidates must pass these gates:

1. Replay known official seeds using their observed seat.
2. Report player-0 and player-1 results separately.
3. Compare against both plain v18 and `mc_v1` on held-out seeds.
4. Include captured official opponent traces as stress tests.
5. Prefer conditional market changes over one global sell multiplier.

`market_v2` keeps the v18 farm route. It uses the normal scheduled quantity when
a product is below its base price, doubles the quantity at or above base price,
and requests 4x liquidation on day 29. Price already encodes shared market
inventory, so a separate inventory threshold is unnecessary.

Across the eight observed official seeds against v18, `market_v2` preserved the
same win counts as `mc_v1` while improving average margin from -109.9 to +50.4
in player 0 and from +813.6 to +886.2 in player 1. On eight held-out seeds it
again preserved win counts while improving average margin in both seats.

## Top-player replay evidence

Episode `90104951` (seed `802179968`) contains current leaderboard leader
`somewhere after` in player 1 against `lucaskna` in player 0. The leader lost
this individual game, 103,256 to 109,349. A high rating therefore means strong
aggregate matchmaking performance, not winning every episode.

The two agents matched on 544 of 720 turns and converged on almost the same farm:
12 hands, three quadrants, eight cows, six sheep, and matching late crop layouts.
The 6,093-coin final difference was therefore primarily economic. `somewhere
after` was ahead on day 11, then fell behind during the late market phase. Its
recorded actions attempted fewer sales and much less wheat buying and selling.

This single replay does not establish the top agent's general policy, and replay
order quantities are requested rather than guaranteed executed transactions.
It does show that agents with nearly identical production can separate by
thousands of coins through market timing and quantity selection alone.

## Search loop

```text
generate policy parameters
→ run complete seasons on fixed seeds
→ replay official seeds in their observed seats
→ report both seats separately
→ rank wins first, margin second
→ validate on unseen seeds
→ inline the winning policy into a self-contained main.py
→ submit a new Kaggle version
```

No runtime training, network access, or LLM calls belong in the submitted
agent. Training happens offline through simulator rollouts; the final file
must be a deterministic executable policy.

## Market v3: seat-0 search

Episode `90156235` showed large wheat orders by the opponent immediately around
town-demand turns. Two full-game searches rejected both naive wheat quantity
multipliers and a buy-then-sell carry overlay; both reduced final cash. The
replay quantities were part of a coordinated market schedule, not an isolated
profitable rule that could be copied safely.

The useful mutation was simpler: put existing SELL orders first, multiply
non-wheat quantities by 1.25 below base price and 3 at or above base price, and
request 8x liquidation on day 29. Selection used player 0 only because all
recent official placements for this submission family were in that seat.

Against `mc_v1` and `market_v2` on training seeds `386191385` and `1756606199`,
market-v3 won 4/4 with average margin +600.8 and worst margin +389; market-v2
won 0/4 with average margin -700.8. An independent run of the packaged files on
held-out seeds 1–12 improved from 7/24 to 16/24 wins and average margin from
-2,046.5 to -151.2. The negative average means the policy is an improvement,
not a universal win.
