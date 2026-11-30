COMPLETE: 24/24 games.

Score of the ROW agent against the COLUMN agent (1 = always wins):

|                                                                                                                | ab2-mcts-proposal:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,mcts_fraction=0.15,mcts_max_seconds=0.225 | ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000 |
|----------------------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------|----------------------------------------------------------------|
| ab2-mcts-proposal:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,mcts_fraction=0.15,mcts_max_seconds=0.225 |                                                       —                                                        |                           0.50±0.13                            |
| ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000                                                 |                                                   0.50±0.13                                                    |                               —                                |

| Rank | Agent | Elo | Score | Games | Max s | p95 s | Timeouts | Faults |
|---|---|---|---|---|---|---|---|---|
| 1 | ab2-mcts-proposal:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,mcts_fraction=0.15,mcts_max_seconds=0.225 | +0 | 0.500 | 24 | 1.52 | 1.50 | 0 | 0 |
| 2 | ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000 | +0 | 0.500 | 24 | 1.55 | 1.50 | 0 | 0 |

Results for ab2-mcts-proposal:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,mcts_fraction=0.15,mcts_max_seconds=0.225:

| Map | Games | Wins | Draws | Losses | Score |
|---|---|---|---|---|---|
| asymmetric-large-20270221250000 | 4 | 1 | 3 | 0 | 0.625 |
| asymmetric-medium-20270221150000 | 4 | 1 | 0 | 3 | 0.250 |
| asymmetric-small-20270221050000 | 4 | 2 | 0 | 2 | 0.500 |
| symmetric-large-20270221200000 | 4 | 0 | 4 | 0 | 0.500 |
| symmetric-medium-20270221100000 | 4 | 1 | 3 | 0 | 0.625 |
| symmetric-small-20270221000000 | 4 | 0 | 4 | 0 | 0.500 |
