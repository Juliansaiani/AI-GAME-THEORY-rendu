COMPLETE: 48/48 games.

Score of the ROW agent against the COLUMN agent (1 = always wins):

|                                                                 | ab2controle:depth=1,max_depth=24,width=10,extra=0,tt_size=50000 | mcts-v6:iterations=100000 |
|-----------------------------------------------------------------|-----------------------------------------------------------------|---------------------------|
| ab2controle:depth=1,max_depth=24,width=10,extra=0,tt_size=50000 |                                —                                |         0.53±0.13         |
| mcts-v6:iterations=100000                                       |                            0.47±0.13                            |             —             |

| Rank | Agent | Elo | Score | Games | Max s | p95 s | Timeouts | Faults |
|---|---|---|---|---|---|---|---|---|
| 1 | ab2controle:depth=1,max_depth=24,width=10,extra=0,tt_size=50000 | +11 | 0.531 | 48 | 1.51 | 1.50 | 0 | 0 |
| 2 | mcts-v6:iterations=100000 | -11 | 0.469 | 48 | 1.51 | 1.50 | 0 | 0 |

Depths below count individual player turns (plies). Means use completed iterations/rollouts.

| Agent | Mean / max tree depth | Mean / max rollout depth | Extra tactical plies | Multi-group turns | Loop cutoffs | Search wall / CPU s |
|---|---|---|---|---|---|---|
| mcts-v6:iterations=100000 | 3.28 / 7 | 5.74 / 6 | 0 | 0 | 0 | 5296.53 / 5278.03 |

Results for ab2controle:depth=1,max_depth=24,width=10,extra=0,tt_size=50000:

| Map | Games | Wins | Draws | Losses | Score |
|---|---|---|---|---|---|
| asymmetric-large-20270411250000 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-large-20270411250001 | 4 | 1 | 0 | 3 | 0.250 |
| asymmetric-medium-20270411150000 | 4 | 3 | 0 | 1 | 0.750 |
| asymmetric-medium-20270411150001 | 4 | 1 | 1 | 2 | 0.375 |
| asymmetric-small-20270411050000 | 4 | 1 | 0 | 3 | 0.250 |
| asymmetric-small-20270411050001 | 4 | 2 | 0 | 2 | 0.500 |
| symmetric-large-20270411200000 | 4 | 3 | 0 | 1 | 0.750 |
| symmetric-large-20270411200001 | 4 | 4 | 0 | 0 | 1.000 |
| symmetric-medium-20270411100000 | 4 | 2 | 1 | 1 | 0.625 |
| symmetric-medium-20270411100001 | 4 | 2 | 0 | 2 | 0.500 |
| symmetric-small-20270411000000 | 4 | 1 | 1 | 2 | 0.375 |
| symmetric-small-20270411000001 | 4 | 0 | 4 | 0 | 0.500 |
