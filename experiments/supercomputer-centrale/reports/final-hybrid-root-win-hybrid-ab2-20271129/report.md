COMPLETE: 24/24 games.

Score of the ROW agent against the COLUMN agent (1 = always wins):

|                                                                                                                | ab2-mcts-proposal:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,mcts_fraction=0.15,mcts_max_seconds=0.225 | ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000 |
|----------------------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------|----------------------------------------------------------------|
| ab2-mcts-proposal:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,mcts_fraction=0.15,mcts_max_seconds=0.225 |                                                       —                                                        |                           0.56±0.16                            |
| ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000                                                 |                                                   0.44±0.16                                                    |                               —                                |

| Rank | Agent | Elo | Score | Games | Max s | p95 s | Timeouts | Faults |
|---|---|---|---|---|---|---|---|---|
| 1 | ab2-mcts-proposal:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,mcts_fraction=0.15,mcts_max_seconds=0.225 | +21 | 0.562 | 24 | 1.53 | 1.50 | 0 | 0 |
| 2 | ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000 | -21 | 0.438 | 24 | 1.54 | 1.50 | 0 | 0 |

Results for ab2-mcts-proposal:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,mcts_fraction=0.15,mcts_max_seconds=0.225:

| Map | Games | Wins | Draws | Losses | Score |
|---|---|---|---|---|---|
| asymmetric-large-20271129250000 | 4 | 2 | 1 | 1 | 0.625 |
| asymmetric-medium-20271129150000 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-small-20271129050000 | 4 | 1 | 1 | 2 | 0.375 |
| symmetric-large-20271129200000 | 4 | 0 | 4 | 0 | 0.500 |
| symmetric-medium-20271129100000 | 4 | 1 | 3 | 0 | 0.625 |
| symmetric-small-20271129000000 | 4 | 3 | 0 | 1 | 0.750 |
