COMPLETE: 48/48 games.

Score of the ROW agent against the COLUMN agent (1 = always wins):

|                           | mcts-v6:iterations=100000 | mcts-v5:iterations=100000 |
|---------------------------|---------------------------|---------------------------|
| mcts-v6:iterations=100000 |             —             |         0.45±0.12         |
| mcts-v5:iterations=100000 |         0.55±0.12         |             —             |

| Rank | Agent | Elo | Score | Games | Max s | p95 s | Timeouts | Faults |
|---|---|---|---|---|---|---|---|---|
| 1 | mcts-v5:iterations=100000 | +18 | 0.552 | 48 | 1.51 | 1.50 | 0 | 0 |
| 2 | mcts-v6:iterations=100000 | -18 | 0.448 | 48 | 1.51 | 1.50 | 0 | 0 |

Depths below count individual player turns (plies). Means use completed iterations/rollouts.

| Agent | Mean / max tree depth | Mean / max rollout depth | Extra tactical plies | Multi-group turns | Loop cutoffs | Search wall / CPU s |
|---|---|---|---|---|---|---|
| mcts-v5:iterations=100000 | 3.27 / 7 | 5.74 / 6 | 0 | 0 | 0 | 4206.08 / 4191.56 |
| mcts-v6:iterations=100000 | 3.29 / 6 | 5.76 / 6 | 0 | 0 | 0 | 4201.54 / 4186.81 |

Results for mcts-v6:iterations=100000:

| Map | Games | Wins | Draws | Losses | Score |
|---|---|---|---|---|---|
| asymmetric-large-20261222250000 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-large-20261222250001 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-medium-20261222150000 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-medium-20261222150001 | 4 | 1 | 2 | 1 | 0.500 |
| asymmetric-small-20261222050000 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-small-20261222050001 | 4 | 0 | 4 | 0 | 0.500 |
| symmetric-large-20261222200000 | 4 | 1 | 2 | 1 | 0.500 |
| symmetric-large-20261222200001 | 4 | 0 | 3 | 1 | 0.375 |
| symmetric-medium-20261222100000 | 4 | 0 | 0 | 4 | 0.000 |
| symmetric-medium-20261222100001 | 4 | 1 | 0 | 3 | 0.250 |
| symmetric-small-20261222000000 | 4 | 3 | 0 | 1 | 0.750 |
| symmetric-small-20261222000001 | 4 | 2 | 0 | 2 | 0.500 |
