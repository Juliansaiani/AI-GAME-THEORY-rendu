COMPLETE: 24/24 games.

Score of the ROW agent against the COLUMN agent (1 = always wins):

|                                                                                                                | hybrid-root-win:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,mcts_fraction=0.15,mcts_max_seconds=0.225 | ab2-mcts-proposal:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,mcts_fraction=0.15,mcts_max_seconds=0.225 |
|----------------------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------|
| hybrid-root-win:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,mcts_fraction=0.15,mcts_max_seconds=0.225   |                                                      —                                                       |                                                   0.48±0.16                                                    |
| ab2-mcts-proposal:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,mcts_fraction=0.15,mcts_max_seconds=0.225 |                                                  0.52±0.16                                                   |                                                       —                                                        |

| Rank | Agent | Elo | Score | Games | Max s | p95 s | Timeouts | Faults |
|---|---|---|---|---|---|---|---|---|
| 1 | ab2-mcts-proposal:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,mcts_fraction=0.15,mcts_max_seconds=0.225 | +7 | 0.521 | 24 | 1.54 | 1.50 | 0 | 0 |
| 2 | hybrid-root-win:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,mcts_fraction=0.15,mcts_max_seconds=0.225 | -7 | 0.479 | 24 | 1.54 | 1.50 | 0 | 0 |

Results for hybrid-root-win:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,mcts_fraction=0.15,mcts_max_seconds=0.225:

| Map | Games | Wins | Draws | Losses | Score |
|---|---|---|---|---|---|
| asymmetric-large-20271129250000 | 4 | 1 | 2 | 1 | 0.500 |
| asymmetric-medium-20271129150000 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-small-20271129050000 | 4 | 2 | 0 | 2 | 0.500 |
| symmetric-large-20271129200000 | 4 | 0 | 4 | 0 | 0.500 |
| symmetric-medium-20271129100000 | 4 | 0 | 3 | 1 | 0.375 |
| symmetric-small-20271129000000 | 4 | 2 | 0 | 2 | 0.500 |
