COMPLETE: 96/96 games.

Score of the ROW agent against the COLUMN agent (1 = always wins):

|                                                                                                                | ab2-mcts-proposal:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,mcts_fraction=0.15,mcts_max_seconds=0.225 | mcts-v1:iterations=100000 |
|----------------------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------|---------------------------|
| ab2-mcts-proposal:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,mcts_fraction=0.15,mcts_max_seconds=0.225 |                                                       —                                                        |         0.70±0.09         |
| mcts-v1:iterations=100000                                                                                      |                                                   0.30±0.09                                                    |             —             |

| Rank | Agent | Elo | Score | Games | Max s | p95 s | Timeouts | Faults |
|---|---|---|---|---|---|---|---|---|
| 1 | ab2-mcts-proposal:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,mcts_fraction=0.15,mcts_max_seconds=0.225 | +74 | 0.703 | 96 | 1.56 | 1.50 | 0 | 0 |
| 2 | mcts-v1:iterations=100000 | -74 | 0.297 | 96 | 1.52 | 1.50 | 0 | 0 |

Depths below count individual player turns (plies). Means use completed iterations/rollouts.

| Agent | Mean / max tree depth | Mean / max rollout depth | Extra tactical plies | Multi-group turns | Loop cutoffs | Search wall / CPU s |
|---|---|---|---|---|---|---|
| mcts-v1:iterations=100000 | 3.25 / 7 | 5.64 / 6 | 0 | 0 | 0 | 10679.88 / 10634.11 |

Results for ab2-mcts-proposal:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,mcts_fraction=0.15,mcts_max_seconds=0.225:

| Map | Games | Wins | Draws | Losses | Score |
|---|---|---|---|---|---|
| asymmetric-large-20270301250000 | 4 | 4 | 0 | 0 | 1.000 |
| asymmetric-large-20270301250001 | 4 | 2 | 1 | 1 | 0.625 |
| asymmetric-large-20270301250002 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-large-20270301250003 | 4 | 3 | 0 | 1 | 0.750 |
| asymmetric-medium-20270301150000 | 4 | 4 | 0 | 0 | 1.000 |
| asymmetric-medium-20270301150001 | 4 | 4 | 0 | 0 | 1.000 |
| asymmetric-medium-20270301150002 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-medium-20270301150003 | 4 | 4 | 0 | 0 | 1.000 |
| asymmetric-small-20270301050000 | 4 | 3 | 0 | 1 | 0.750 |
| asymmetric-small-20270301050001 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-small-20270301050002 | 4 | 3 | 0 | 1 | 0.750 |
| asymmetric-small-20270301050003 | 4 | 3 | 0 | 1 | 0.750 |
| symmetric-large-20270301200000 | 4 | 3 | 0 | 1 | 0.750 |
| symmetric-large-20270301200001 | 4 | 3 | 0 | 1 | 0.750 |
| symmetric-large-20270301200002 | 4 | 1 | 1 | 2 | 0.375 |
| symmetric-large-20270301200003 | 4 | 4 | 0 | 0 | 1.000 |
| symmetric-medium-20270301100000 | 4 | 3 | 1 | 0 | 0.875 |
| symmetric-medium-20270301100001 | 4 | 3 | 0 | 1 | 0.750 |
| symmetric-medium-20270301100002 | 4 | 3 | 0 | 1 | 0.750 |
| symmetric-medium-20270301100003 | 4 | 2 | 0 | 2 | 0.500 |
| symmetric-small-20270301000000 | 4 | 2 | 0 | 2 | 0.500 |
| symmetric-small-20270301000001 | 4 | 0 | 4 | 0 | 0.500 |
| symmetric-small-20270301000002 | 4 | 2 | 0 | 2 | 0.500 |
| symmetric-small-20270301000003 | 4 | 2 | 0 | 2 | 0.500 |
