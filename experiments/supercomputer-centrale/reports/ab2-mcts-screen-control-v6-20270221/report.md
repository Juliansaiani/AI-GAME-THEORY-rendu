COMPLETE: 24/24 games.

Score of the ROW agent against the COLUMN agent (1 = always wins):

|                                                                | ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000 | mcts-v6:iterations=100000 |
|----------------------------------------------------------------|----------------------------------------------------------------|---------------------------|
| ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000 |                               —                                |         0.54±0.19         |
| mcts-v6:iterations=100000                                      |                           0.46±0.19                            |             —             |

| Rank | Agent | Elo | Score | Games | Max s | p95 s | Timeouts | Faults |
|---|---|---|---|---|---|---|---|---|
| 1 | ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000 | +14 | 0.542 | 24 | 1.51 | 1.50 | 0 | 0 |
| 2 | mcts-v6:iterations=100000 | -14 | 0.458 | 24 | 1.51 | 1.50 | 0 | 0 |

Depths below count individual player turns (plies). Means use completed iterations/rollouts.

| Agent | Mean / max tree depth | Mean / max rollout depth | Extra tactical plies | Multi-group turns | Loop cutoffs | Search wall / CPU s |
|---|---|---|---|---|---|---|
| mcts-v6:iterations=100000 | 3.34 / 6 | 5.76 / 6 | 0 | 0 | 0 | 2934.00 / 2923.50 |

Results for ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000:

| Map | Games | Wins | Draws | Losses | Score |
|---|---|---|---|---|---|
| asymmetric-large-20270221250000 | 4 | 4 | 0 | 0 | 1.000 |
| asymmetric-medium-20270221150000 | 4 | 1 | 0 | 3 | 0.250 |
| asymmetric-small-20270221050000 | 4 | 1 | 0 | 3 | 0.250 |
| symmetric-large-20270221200000 | 4 | 2 | 1 | 1 | 0.625 |
| symmetric-medium-20270221100000 | 4 | 1 | 0 | 3 | 0.250 |
| symmetric-small-20270221000000 | 4 | 3 | 1 | 0 | 0.875 |
