COMPLETE: 48/48 games.

Score of the ROW agent against the COLUMN agent (1 = always wins):

|                                                                | ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000 | mcts-v6:iterations=100000 |
|----------------------------------------------------------------|----------------------------------------------------------------|---------------------------|
| ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000 |                               —                                |         0.61±0.13         |
| mcts-v6:iterations=100000                                      |                           0.39±0.13                            |             —             |

| Rank | Agent | Elo | Score | Games | Max s | p95 s | Timeouts | Faults |
|---|---|---|---|---|---|---|---|---|
| 1 | ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000 | +40 | 0.615 | 48 | 1.54 | 1.50 | 0 | 0 |
| 2 | mcts-v6:iterations=100000 | -40 | 0.385 | 48 | 1.51 | 1.50 | 0 | 0 |

Depths below count individual player turns (plies). Means use completed iterations/rollouts.

| Agent | Mean / max tree depth | Mean / max rollout depth | Extra tactical plies | Multi-group turns | Loop cutoffs | Search wall / CPU s |
|---|---|---|---|---|---|---|
| mcts-v6:iterations=100000 | 3.32 / 8 | 5.59 / 6 | 0 | 0 | 0 | 5254.49 / 5236.05 |

Results for ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000:

| Map | Games | Wins | Draws | Losses | Score |
|---|---|---|---|---|---|
| train-large-202611270000 | 4 | 3 | 0 | 1 | 0.750 |
| train-large-202611270001 | 4 | 3 | 0 | 1 | 0.750 |
| train-large-202611270002 | 4 | 1 | 1 | 2 | 0.375 |
| train-large-202611270003 | 4 | 2 | 0 | 2 | 0.500 |
| train-medium-202611270000 | 4 | 2 | 1 | 1 | 0.625 |
| train-medium-202611270001 | 4 | 2 | 0 | 2 | 0.500 |
| train-medium-202611270002 | 4 | 3 | 0 | 1 | 0.750 |
| train-medium-202611270003 | 4 | 3 | 0 | 1 | 0.750 |
| train-small-202611270000 | 4 | 2 | 0 | 2 | 0.500 |
| train-small-202611270001 | 4 | 2 | 1 | 1 | 0.625 |
| train-small-202611270002 | 4 | 2 | 0 | 2 | 0.500 |
| train-small-202611270003 | 4 | 3 | 0 | 1 | 0.750 |
