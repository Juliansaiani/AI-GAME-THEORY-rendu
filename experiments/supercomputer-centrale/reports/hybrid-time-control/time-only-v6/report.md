COMPLETE: 48/48 games.

Score of the ROW agent against the COLUMN agent (1 = always wins):

|                                                                                                                    | ab2-time-only-control:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,mcts_fraction=0.15,mcts_max_seconds=0.225 | mcts-v6:iterations=100000 |
|--------------------------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------|---------------------------|
| ab2-time-only-control:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,mcts_fraction=0.15,mcts_max_seconds=0.225 |                                                         —                                                          |         0.68±0.12         |
| mcts-v6:iterations=100000                                                                                          |                                                     0.32±0.12                                                      |             —             |

| Rank | Agent | Elo | Score | Games | Max s | p95 s | Timeouts | Faults |
|---|---|---|---|---|---|---|---|---|
| 1 | ab2-time-only-control:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,mcts_fraction=0.15,mcts_max_seconds=0.225 | +64 | 0.677 | 48 | 1.54 | 1.50 | 0 | 0 |
| 2 | mcts-v6:iterations=100000 | -64 | 0.323 | 48 | 1.51 | 1.50 | 0 | 0 |

Depths below count individual player turns (plies). Means use completed iterations/rollouts.

| Agent | Mean / max tree depth | Mean / max rollout depth | Extra tactical plies | Multi-group turns | Loop cutoffs | Search wall / CPU s |
|---|---|---|---|---|---|---|
| mcts-v6:iterations=100000 | 3.37 / 7 | 5.67 / 6 | 0 | 0 | 0 | 5243.99 / 5227.50 |

Results for ab2-time-only-control:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,mcts_fraction=0.15,mcts_max_seconds=0.225:

| Map | Games | Wins | Draws | Losses | Score |
|---|---|---|---|---|---|
| asymmetric-large-20270501250000 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-large-20270501250001 | 4 | 4 | 0 | 0 | 1.000 |
| asymmetric-medium-20270501150000 | 4 | 0 | 4 | 0 | 0.500 |
| asymmetric-medium-20270501150001 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-small-20270501050000 | 4 | 3 | 0 | 1 | 0.750 |
| asymmetric-small-20270501050001 | 4 | 1 | 0 | 3 | 0.250 |
| symmetric-large-20270501200000 | 4 | 4 | 0 | 0 | 1.000 |
| symmetric-large-20270501200001 | 4 | 4 | 0 | 0 | 1.000 |
| symmetric-medium-20270501100000 | 4 | 2 | 1 | 1 | 0.625 |
| symmetric-medium-20270501100001 | 4 | 3 | 0 | 1 | 0.750 |
| symmetric-small-20270501000000 | 4 | 3 | 0 | 1 | 0.750 |
| symmetric-small-20270501000001 | 4 | 0 | 4 | 0 | 0.500 |
