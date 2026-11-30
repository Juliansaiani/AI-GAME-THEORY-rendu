COMPLETE: 96/96 games.

Score of the ROW agent against the COLUMN agent (1 = always wins):

|                                                                | mcts-v6:iterations=100000 | ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000 |
|----------------------------------------------------------------|---------------------------|----------------------------------------------------------------|
| mcts-v6:iterations=100000                                      |             —             |                           0.49±0.09                            |
| ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000 |         0.51±0.09         |                               —                                |

| Rank | Agent | Elo | Score | Games | Max s | p95 s | Timeouts | Faults |
|---|---|---|---|---|---|---|---|---|
| 1 | ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000 | +2 | 0.505 | 96 | 1.54 | 1.50 | 0 | 0 |
| 2 | mcts-v6:iterations=100000 | -2 | 0.495 | 96 | 1.52 | 1.50 | 0 | 0 |

Depths below count individual player turns (plies). Means use completed iterations/rollouts.

| Agent | Mean / max tree depth | Mean / max rollout depth | Extra tactical plies | Multi-group turns | Loop cutoffs | Search wall / CPU s |
|---|---|---|---|---|---|---|
| mcts-v6:iterations=100000 | 3.29 / 7 | 5.67 / 6 | 0 | 0 | 0 | 10003.55 / 9961.70 |

Results for mcts-v6:iterations=100000:

| Map | Games | Wins | Draws | Losses | Score |
|---|---|---|---|---|---|
| asymmetric-large-20261220250000 | 4 | 1 | 0 | 3 | 0.250 |
| asymmetric-large-20261220250001 | 4 | 1 | 0 | 3 | 0.250 |
| asymmetric-large-20261220250002 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-large-20261220250003 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-medium-20261220150000 | 4 | 1 | 1 | 2 | 0.375 |
| asymmetric-medium-20261220150001 | 4 | 1 | 0 | 3 | 0.250 |
| asymmetric-medium-20261220150002 | 4 | 2 | 1 | 1 | 0.625 |
| asymmetric-medium-20261220150003 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-small-20261220050000 | 4 | 1 | 0 | 3 | 0.250 |
| asymmetric-small-20261220050001 | 4 | 1 | 0 | 3 | 0.250 |
| asymmetric-small-20261220050002 | 4 | 4 | 0 | 0 | 1.000 |
| asymmetric-small-20261220050003 | 4 | 3 | 1 | 0 | 0.875 |
| symmetric-large-20261220200000 | 4 | 1 | 2 | 1 | 0.500 |
| symmetric-large-20261220200001 | 4 | 2 | 1 | 1 | 0.625 |
| symmetric-large-20261220200002 | 4 | 0 | 0 | 4 | 0.000 |
| symmetric-large-20261220200003 | 4 | 0 | 4 | 0 | 0.500 |
| symmetric-medium-20261220100000 | 4 | 2 | 0 | 2 | 0.500 |
| symmetric-medium-20261220100001 | 4 | 1 | 3 | 0 | 0.625 |
| symmetric-medium-20261220100002 | 4 | 3 | 0 | 1 | 0.750 |
| symmetric-medium-20261220100003 | 4 | 2 | 0 | 2 | 0.500 |
| symmetric-small-20261220000000 | 4 | 1 | 2 | 1 | 0.500 |
| symmetric-small-20261220000001 | 4 | 2 | 0 | 2 | 0.500 |
| symmetric-small-20261220000002 | 4 | 2 | 0 | 2 | 0.500 |
| symmetric-small-20261220000003 | 4 | 3 | 0 | 1 | 0.750 |
