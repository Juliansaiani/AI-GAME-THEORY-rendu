COMPLETE: 48/48 games.

Score of the ROW agent against the COLUMN agent (1 = always wins):

|                                                                | mcts-v6:iterations=100000 | ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000 |
|----------------------------------------------------------------|---------------------------|----------------------------------------------------------------|
| mcts-v6:iterations=100000                                      |             —             |                           0.57±0.12                            |
| ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000 |         0.43±0.12         |                               —                                |

| Rank | Agent | Elo | Score | Games | Max s | p95 s | Timeouts | Faults |
|---|---|---|---|---|---|---|---|---|
| 1 | mcts-v6:iterations=100000 | +25 | 0.573 | 48 | 1.51 | 1.50 | 0 | 0 |
| 2 | ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000 | -25 | 0.427 | 48 | 1.54 | 1.50 | 0 | 0 |

Depths below count individual player turns (plies). Means use completed iterations/rollouts.

| Agent | Mean / max tree depth | Mean / max rollout depth | Extra tactical plies | Multi-group turns | Loop cutoffs | Search wall / CPU s |
|---|---|---|---|---|---|---|
| mcts-v6:iterations=100000 | 3.48 / 7 | 5.72 / 6 | 0 | 0 | 0 | 4999.58 / 4982.59 |

Results for mcts-v6:iterations=100000:

| Map | Games | Wins | Draws | Losses | Score |
|---|---|---|---|---|---|
| asymmetric-large-20261222250000 | 4 | 3 | 0 | 1 | 0.750 |
| asymmetric-large-20261222250001 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-medium-20261222150000 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-medium-20261222150001 | 4 | 3 | 1 | 0 | 0.875 |
| asymmetric-small-20261222050000 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-small-20261222050001 | 4 | 0 | 4 | 0 | 0.500 |
| symmetric-large-20261222200000 | 4 | 0 | 3 | 1 | 0.375 |
| symmetric-large-20261222200001 | 4 | 0 | 1 | 3 | 0.125 |
| symmetric-medium-20261222100000 | 4 | 2 | 0 | 2 | 0.500 |
| symmetric-medium-20261222100001 | 4 | 2 | 1 | 1 | 0.625 |
| symmetric-small-20261222000000 | 4 | 4 | 0 | 0 | 1.000 |
| symmetric-small-20261222000001 | 4 | 2 | 1 | 1 | 0.625 |
