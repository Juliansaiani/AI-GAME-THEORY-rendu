COMPLETE: 48/48 games.

Score of the ROW agent against the COLUMN agent (1 = always wins):

|                                                                | ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000 | mcts-v6:iterations=100000 |
|----------------------------------------------------------------|----------------------------------------------------------------|---------------------------|
| ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000 |                               —                                |         0.59±0.12         |
| mcts-v6:iterations=100000                                      |                           0.41±0.12                            |             —             |

| Rank | Agent | Elo | Score | Games | Max s | p95 s | Timeouts | Faults |
|---|---|---|---|---|---|---|---|---|
| 1 | ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000 | +33 | 0.594 | 48 | 1.57 | 1.50 | 0 | 0 |
| 2 | mcts-v6:iterations=100000 | -33 | 0.406 | 48 | 1.51 | 1.50 | 0 | 0 |

Depths below count individual player turns (plies). Means use completed iterations/rollouts.

| Agent | Mean / max tree depth | Mean / max rollout depth | Extra tactical plies | Multi-group turns | Loop cutoffs | Search wall / CPU s |
|---|---|---|---|---|---|---|
| mcts-v6:iterations=100000 | 3.29 / 7 | 5.71 / 6 | 0 | 0 | 0 | 5368.56 / 5336.47 |

Results for ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000:

| Map | Games | Wins | Draws | Losses | Score |
|---|---|---|---|---|---|
| asymmetric-large-20270501250000 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-large-20270501250001 | 4 | 4 | 0 | 0 | 1.000 |
| asymmetric-medium-20270501150000 | 4 | 0 | 4 | 0 | 0.500 |
| asymmetric-medium-20270501150001 | 4 | 0 | 1 | 3 | 0.125 |
| asymmetric-small-20270501050000 | 4 | 3 | 0 | 1 | 0.750 |
| asymmetric-small-20270501050001 | 4 | 1 | 0 | 3 | 0.250 |
| symmetric-large-20270501200000 | 4 | 4 | 0 | 0 | 1.000 |
| symmetric-large-20270501200001 | 4 | 4 | 0 | 0 | 1.000 |
| symmetric-medium-20270501100000 | 4 | 1 | 2 | 1 | 0.500 |
| symmetric-medium-20270501100001 | 4 | 1 | 0 | 3 | 0.250 |
| symmetric-small-20270501000000 | 4 | 3 | 0 | 1 | 0.750 |
| symmetric-small-20270501000001 | 4 | 0 | 4 | 0 | 0.500 |
