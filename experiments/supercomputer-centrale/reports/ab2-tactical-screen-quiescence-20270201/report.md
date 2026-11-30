COMPLETE: 24/24 games.

Score of the ROW agent against the COLUMN agent (1 = always wins):

|                                                                                                | ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,tactical=True,qdepth=1,qwidth=2 | ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000 |
|------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------|----------------------------------------------------------------|
| ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,tactical=True,qdepth=1,qwidth=2 |                                               —                                                |                           0.48±0.12                            |
| ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000                                 |                                           0.52±0.12                                            |                               —                                |

| Rank | Agent | Elo | Score | Games | Max s | p95 s | Timeouts | Faults |
|---|---|---|---|---|---|---|---|---|
| 1 | ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000 | +7 | 0.521 | 24 | 1.53 | 1.50 | 0 | 0 |
| 2 | ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,tactical=True,qdepth=1,qwidth=2 | -7 | 0.479 | 24 | 1.52 | 1.50 | 0 | 0 |

Results for ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,tactical=True,qdepth=1,qwidth=2:

| Map | Games | Wins | Draws | Losses | Score |
|---|---|---|---|---|---|
| asymmetric-large-20270201250000 | 4 | 1 | 2 | 1 | 0.500 |
| asymmetric-medium-20270201150000 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-small-20270201050000 | 4 | 0 | 4 | 0 | 0.500 |
| symmetric-large-20270201200000 | 4 | 0 | 3 | 1 | 0.375 |
| symmetric-medium-20270201100000 | 4 | 1 | 2 | 1 | 0.500 |
| symmetric-small-20270201000000 | 4 | 0 | 4 | 0 | 0.500 |
