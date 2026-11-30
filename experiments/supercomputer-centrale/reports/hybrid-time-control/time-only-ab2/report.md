COMPLETE: 48/48 games.

Score of the ROW agent against the COLUMN agent (1 = always wins):

|                                                                                                                    | ab2-time-only-control:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,mcts_fraction=0.15,mcts_max_seconds=0.225 | ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000 |
|--------------------------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------|----------------------------------------------------------------|
| ab2-time-only-control:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,mcts_fraction=0.15,mcts_max_seconds=0.225 |                                                         —                                                          |                           0.48±0.10                            |
| ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000                                                     |                                                     0.52±0.10                                                      |                               —                                |

| Rank | Agent | Elo | Score | Games | Max s | p95 s | Timeouts | Faults |
|---|---|---|---|---|---|---|---|---|
| 1 | ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000 | +7 | 0.521 | 48 | 1.53 | 1.50 | 0 | 0 |
| 2 | ab2-time-only-control:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,mcts_fraction=0.15,mcts_max_seconds=0.225 | -7 | 0.479 | 48 | 1.51 | 1.50 | 0 | 0 |

Results for ab2-time-only-control:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,mcts_fraction=0.15,mcts_max_seconds=0.225:

| Map | Games | Wins | Draws | Losses | Score |
|---|---|---|---|---|---|
| asymmetric-large-20270501250000 | 4 | 1 | 0 | 3 | 0.250 |
| asymmetric-large-20270501250001 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-medium-20270501150000 | 4 | 0 | 4 | 0 | 0.500 |
| asymmetric-medium-20270501150001 | 4 | 0 | 4 | 0 | 0.500 |
| asymmetric-small-20270501050000 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-small-20270501050001 | 4 | 1 | 1 | 2 | 0.375 |
| symmetric-large-20270501200000 | 4 | 0 | 4 | 0 | 0.500 |
| symmetric-large-20270501200001 | 4 | 1 | 3 | 0 | 0.625 |
| symmetric-medium-20270501100000 | 4 | 1 | 2 | 1 | 0.500 |
| symmetric-medium-20270501100001 | 4 | 2 | 0 | 2 | 0.500 |
| symmetric-small-20270501000000 | 4 | 0 | 4 | 0 | 0.500 |
| symmetric-small-20270501000001 | 4 | 0 | 4 | 0 | 0.500 |
