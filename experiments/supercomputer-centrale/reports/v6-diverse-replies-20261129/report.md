COMPLETE: 72/72 games.

Score of the ROW agent against the COLUMN agent (1 = always wins):

|                                                               | ab2replies:depth=1,max_depth=24,width=7,extra=0,tt_size=50000 | mcts-v6:iterations=100000 |
|---------------------------------------------------------------|---------------------------------------------------------------|---------------------------|
| ab2replies:depth=1,max_depth=24,width=7,extra=0,tt_size=50000 |                               —                               |         0.61±0.11         |
| mcts-v6:iterations=100000                                     |                           0.39±0.11                           |             —             |

| Rank | Agent | Elo | Score | Games | Max s | p95 s | Timeouts | Faults |
|---|---|---|---|---|---|---|---|---|
| 1 | ab2replies:depth=1,max_depth=24,width=7,extra=0,tt_size=50000 | +39 | 0.611 | 72 | 1.54 | 1.50 | 0 | 0 |
| 2 | mcts-v6:iterations=100000 | -39 | 0.389 | 72 | 1.51 | 1.50 | 0 | 0 |

Depths below count individual player turns (plies). Means use completed iterations/rollouts.

| Agent | Mean / max tree depth | Mean / max rollout depth | Extra tactical plies | Multi-group turns | Loop cutoffs | Search wall / CPU s |
|---|---|---|---|---|---|---|
| mcts-v6:iterations=100000 | 3.22 / 7 | 5.71 / 6 | 0 | 0 | 0 | 6889.48 / 6865.17 |

Results for ab2replies:depth=1,max_depth=24,width=7,extra=0,tt_size=50000:

| Map | Games | Wins | Draws | Losses | Score |
|---|---|---|---|---|---|
| train-large-202611290000 | 4 | 3 | 0 | 1 | 0.750 |
| train-large-202611290001 | 4 | 4 | 0 | 0 | 1.000 |
| train-large-202611290002 | 4 | 3 | 0 | 1 | 0.750 |
| train-large-202611290003 | 4 | 3 | 0 | 1 | 0.750 |
| train-large-202611290004 | 4 | 4 | 0 | 0 | 1.000 |
| train-large-202611290005 | 4 | 4 | 0 | 0 | 1.000 |
| train-medium-202611290000 | 4 | 0 | 1 | 3 | 0.125 |
| train-medium-202611290001 | 4 | 1 | 0 | 3 | 0.250 |
| train-medium-202611290002 | 4 | 3 | 1 | 0 | 0.875 |
| train-medium-202611290003 | 4 | 2 | 2 | 0 | 0.750 |
| train-medium-202611290004 | 4 | 3 | 1 | 0 | 0.875 |
| train-medium-202611290005 | 4 | 1 | 1 | 2 | 0.375 |
| train-small-202611290000 | 4 | 2 | 0 | 2 | 0.500 |
| train-small-202611290001 | 4 | 1 | 0 | 3 | 0.250 |
| train-small-202611290002 | 4 | 1 | 0 | 3 | 0.250 |
| train-small-202611290003 | 4 | 1 | 0 | 3 | 0.250 |
| train-small-202611290004 | 4 | 0 | 2 | 2 | 0.250 |
| train-small-202611290005 | 4 | 4 | 0 | 0 | 1.000 |
