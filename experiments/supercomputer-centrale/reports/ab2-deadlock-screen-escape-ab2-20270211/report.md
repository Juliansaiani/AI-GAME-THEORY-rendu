COMPLETE: 24/24 games.

Score of the ROW agent against the COLUMN agent (1 = always wins):

|                                                                                                            | ab2-deadlock-escape:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,repeat_weight=0.01,history_limit=24 | ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000 |
|------------------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------|----------------------------------------------------------------|
| ab2-deadlock-escape:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,repeat_weight=0.01,history_limit=24 |                                                     —                                                      |                           0.50±0.17                            |
| ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000                                             |                                                 0.50±0.17                                                  |                               —                                |

| Rank | Agent | Elo | Score | Games | Max s | p95 s | Timeouts | Faults |
|---|---|---|---|---|---|---|---|---|
| 1 | ab2-deadlock-escape:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,repeat_weight=0.01,history_limit=24 | +0 | 0.500 | 24 | 1.52 | 1.50 | 0 | 0 |
| 2 | ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000 | +0 | 0.500 | 24 | 1.54 | 1.50 | 0 | 0 |

Results for ab2-deadlock-escape:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,repeat_weight=0.01,history_limit=24:

| Map | Games | Wins | Draws | Losses | Score |
|---|---|---|---|---|---|
| asymmetric-large-20270211250000 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-medium-20270211150000 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-small-20270211050000 | 4 | 2 | 0 | 2 | 0.500 |
| symmetric-large-20270211200000 | 4 | 1 | 2 | 1 | 0.500 |
| symmetric-medium-20270211100000 | 4 | 1 | 2 | 1 | 0.500 |
| symmetric-small-20270211000000 | 4 | 1 | 2 | 1 | 0.500 |
