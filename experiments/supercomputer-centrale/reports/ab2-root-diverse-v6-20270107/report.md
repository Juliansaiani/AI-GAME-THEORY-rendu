COMPLETE: 96/96 games.

Score of the ROW agent against the COLUMN agent (1 = always wins):

|                                                                                                   | ab2-root-diverse:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,diversity_slots=2,expansion=3 | mcts-v6:iterations=100000 |
|---------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------------|---------------------------|
| ab2-root-diverse:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,diversity_slots=2,expansion=3 |                                                 —                                                 |         0.65±0.09         |
| mcts-v6:iterations=100000                                                                         |                                             0.35±0.09                                             |             —             |

| Rank | Agent | Elo | Score | Games | Max s | p95 s | Timeouts | Faults |
|---|---|---|---|---|---|---|---|---|
| 1 | ab2-root-diverse:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,diversity_slots=2,expansion=3 | +54 | 0.651 | 96 | 1.60 | 1.50 | 0 | 0 |
| 2 | mcts-v6:iterations=100000 | -54 | 0.349 | 96 | 1.52 | 1.51 | 0 | 0 |

Depths below count individual player turns (plies). Means use completed iterations/rollouts.

| Agent | Mean / max tree depth | Mean / max rollout depth | Extra tactical plies | Multi-group turns | Loop cutoffs | Search wall / CPU s |
|---|---|---|---|---|---|---|
| mcts-v6:iterations=100000 | 3.28 / 7 | 5.65 / 6 | 0 | 0 | 0 | 10529.24 / 10354.76 |

Results for ab2-root-diverse:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,diversity_slots=2,expansion=3:

| Map | Games | Wins | Draws | Losses | Score |
|---|---|---|---|---|---|
| asymmetric-large-20270107250000 | 4 | 4 | 0 | 0 | 1.000 |
| asymmetric-large-20270107250001 | 4 | 4 | 0 | 0 | 1.000 |
| asymmetric-large-20270107250002 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-large-20270107250003 | 4 | 4 | 0 | 0 | 1.000 |
| asymmetric-medium-20270107150000 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-medium-20270107150001 | 4 | 0 | 4 | 0 | 0.500 |
| asymmetric-medium-20270107150002 | 4 | 3 | 0 | 1 | 0.750 |
| asymmetric-medium-20270107150003 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-small-20270107050000 | 4 | 1 | 0 | 3 | 0.250 |
| asymmetric-small-20270107050001 | 4 | 3 | 1 | 0 | 0.875 |
| asymmetric-small-20270107050002 | 4 | 1 | 0 | 3 | 0.250 |
| asymmetric-small-20270107050003 | 4 | 0 | 0 | 4 | 0.000 |
| symmetric-large-20270107200000 | 4 | 3 | 1 | 0 | 0.875 |
| symmetric-large-20270107200001 | 4 | 3 | 0 | 1 | 0.750 |
| symmetric-large-20270107200002 | 4 | 1 | 3 | 0 | 0.625 |
| symmetric-large-20270107200003 | 4 | 2 | 2 | 0 | 0.750 |
| symmetric-medium-20270107100000 | 4 | 1 | 3 | 0 | 0.625 |
| symmetric-medium-20270107100001 | 4 | 3 | 1 | 0 | 0.875 |
| symmetric-medium-20270107100002 | 4 | 2 | 0 | 2 | 0.500 |
| symmetric-medium-20270107100003 | 4 | 4 | 0 | 0 | 1.000 |
| symmetric-small-20270107000000 | 4 | 4 | 0 | 0 | 1.000 |
| symmetric-small-20270107000001 | 4 | 2 | 0 | 2 | 0.500 |
| symmetric-small-20270107000002 | 4 | 2 | 0 | 2 | 0.500 |
| symmetric-small-20270107000003 | 4 | 2 | 0 | 2 | 0.500 |
