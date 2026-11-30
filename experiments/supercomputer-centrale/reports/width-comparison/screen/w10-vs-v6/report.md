COMPLETE: 48/48 games.

Score of the ROW agent against the COLUMN agent (1 = always wins):

|                                                                 | ab2controle:depth=1,max_depth=24,width=10,extra=0,tt_size=50000 | mcts-v6:iterations=100000 |
|-----------------------------------------------------------------|-----------------------------------------------------------------|---------------------------|
| ab2controle:depth=1,max_depth=24,width=10,extra=0,tt_size=50000 |                                —                                |         0.51±0.14         |
| mcts-v6:iterations=100000                                       |                            0.49±0.14                            |             —             |

| Rank | Agent | Elo | Score | Games | Max s | p95 s | Timeouts | Faults |
|---|---|---|---|---|---|---|---|---|
| 1 | ab2controle:depth=1,max_depth=24,width=10,extra=0,tt_size=50000 | +4 | 0.510 | 48 | 1.54 | 1.50 | 0 | 0 |
| 2 | mcts-v6:iterations=100000 | -4 | 0.490 | 48 | 1.52 | 1.50 | 0 | 0 |

Depths below count individual player turns (plies). Means use completed iterations/rollouts.

| Agent | Mean / max tree depth | Mean / max rollout depth | Extra tactical plies | Multi-group turns | Loop cutoffs | Search wall / CPU s |
|---|---|---|---|---|---|---|
| mcts-v6:iterations=100000 | 3.30 / 7 | 5.62 / 6 | 0 | 0 | 0 | 5356.57 / 5336.37 |

Results for ab2controle:depth=1,max_depth=24,width=10,extra=0,tt_size=50000:

| Map | Games | Wins | Draws | Losses | Score |
|---|---|---|---|---|---|
| asymmetric-large-20270331250000 | 4 | 1 | 1 | 2 | 0.375 |
| asymmetric-large-20270331250001 | 4 | 1 | 1 | 2 | 0.375 |
| asymmetric-medium-20270331150000 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-medium-20270331150001 | 4 | 1 | 1 | 2 | 0.375 |
| asymmetric-small-20270331050000 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-small-20270331050001 | 4 | 3 | 0 | 1 | 0.750 |
| symmetric-large-20270331200000 | 4 | 3 | 0 | 1 | 0.750 |
| symmetric-large-20270331200001 | 4 | 2 | 0 | 2 | 0.500 |
| symmetric-medium-20270331100000 | 4 | 1 | 0 | 3 | 0.250 |
| symmetric-medium-20270331100001 | 4 | 3 | 0 | 1 | 0.750 |
| symmetric-small-20270331000000 | 4 | 2 | 0 | 2 | 0.500 |
| symmetric-small-20270331000001 | 4 | 2 | 0 | 2 | 0.500 |
