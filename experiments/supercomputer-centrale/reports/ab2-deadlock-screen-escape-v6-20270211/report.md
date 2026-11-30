COMPLETE: 24/24 games.

Score of the ROW agent against the COLUMN agent (1 = always wins):

|                                                                                                            | ab2-deadlock-escape:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,repeat_weight=0.01,history_limit=24 | mcts-v6:iterations=100000 |
|------------------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------|---------------------------|
| ab2-deadlock-escape:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,repeat_weight=0.01,history_limit=24 |                                                     —                                                      |         0.58±0.20         |
| mcts-v6:iterations=100000                                                                                  |                                                 0.42±0.20                                                  |             —             |

| Rank | Agent | Elo | Score | Games | Max s | p95 s | Timeouts | Faults |
|---|---|---|---|---|---|---|---|---|
| 1 | ab2-deadlock-escape:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,repeat_weight=0.01,history_limit=24 | +29 | 0.583 | 24 | 1.53 | 1.50 | 0 | 0 |
| 2 | mcts-v6:iterations=100000 | -29 | 0.417 | 24 | 1.51 | 1.50 | 0 | 0 |

Depths below count individual player turns (plies). Means use completed iterations/rollouts.

| Agent | Mean / max tree depth | Mean / max rollout depth | Extra tactical plies | Multi-group turns | Loop cutoffs | Search wall / CPU s |
|---|---|---|---|---|---|---|
| mcts-v6:iterations=100000 | 3.18 / 7 | 5.71 / 6 | 0 | 0 | 0 | 2539.51 / 2533.23 |

Results for ab2-deadlock-escape:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,repeat_weight=0.01,history_limit=24:

| Map | Games | Wins | Draws | Losses | Score |
|---|---|---|---|---|---|
| asymmetric-large-20270211250000 | 4 | 1 | 0 | 3 | 0.250 |
| asymmetric-medium-20270211150000 | 4 | 3 | 0 | 1 | 0.750 |
| asymmetric-small-20270211050000 | 4 | 2 | 0 | 2 | 0.500 |
| symmetric-large-20270211200000 | 4 | 4 | 0 | 0 | 1.000 |
| symmetric-medium-20270211100000 | 4 | 3 | 0 | 1 | 0.750 |
| symmetric-small-20270211000000 | 4 | 1 | 0 | 3 | 0.250 |
