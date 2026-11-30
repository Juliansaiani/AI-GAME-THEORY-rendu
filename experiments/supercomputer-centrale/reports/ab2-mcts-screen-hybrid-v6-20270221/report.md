COMPLETE: 24/24 games.

Score of the ROW agent against the COLUMN agent (1 = always wins):

|                                                                                                                | ab2-mcts-proposal:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,mcts_fraction=0.15,mcts_max_seconds=0.225 | mcts-v6:iterations=100000 |
|----------------------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------|---------------------------|
| ab2-mcts-proposal:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,mcts_fraction=0.15,mcts_max_seconds=0.225 |                                                       —                                                        |         0.73±0.16         |
| mcts-v6:iterations=100000                                                                                      |                                                   0.27±0.16                                                    |             —             |

| Rank | Agent | Elo | Score | Games | Max s | p95 s | Timeouts | Faults |
|---|---|---|---|---|---|---|---|---|
| 1 | ab2-mcts-proposal:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,mcts_fraction=0.15,mcts_max_seconds=0.225 | +84 | 0.729 | 24 | 1.53 | 1.50 | 0 | 0 |
| 2 | mcts-v6:iterations=100000 | -84 | 0.271 | 24 | 1.51 | 1.50 | 0 | 0 |

Depths below count individual player turns (plies). Means use completed iterations/rollouts.

| Agent | Mean / max tree depth | Mean / max rollout depth | Extra tactical plies | Multi-group turns | Loop cutoffs | Search wall / CPU s |
|---|---|---|---|---|---|---|
| mcts-v6:iterations=100000 | 3.25 / 6 | 5.74 / 6 | 0 | 0 | 0 | 3031.47 / 3020.59 |

Results for ab2-mcts-proposal:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,mcts_fraction=0.15,mcts_max_seconds=0.225:

| Map | Games | Wins | Draws | Losses | Score |
|---|---|---|---|---|---|
| asymmetric-large-20270221250000 | 4 | 4 | 0 | 0 | 1.000 |
| asymmetric-medium-20270221150000 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-small-20270221050000 | 4 | 1 | 0 | 3 | 0.250 |
| symmetric-large-20270221200000 | 4 | 2 | 2 | 0 | 0.750 |
| symmetric-medium-20270221100000 | 4 | 4 | 0 | 0 | 1.000 |
| symmetric-small-20270221000000 | 4 | 3 | 1 | 0 | 0.875 |
