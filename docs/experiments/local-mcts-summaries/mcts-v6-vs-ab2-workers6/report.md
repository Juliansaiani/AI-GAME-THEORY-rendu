COMPLETE: 32/32 games.

Score of the ROW agent against the COLUMN agent (1 = always wins):

|                                                           | mcts-v6:iterations=100000 | ab2exp:depth=1,max_depth=24,width=7,extra=0,tt_size=50000 |
|-----------------------------------------------------------|---------------------------|-----------------------------------------------------------|
| mcts-v6:iterations=100000                                 |             —             |                         0.66±0.13                         |
| ab2exp:depth=1,max_depth=24,width=7,extra=0,tt_size=50000 |         0.34±0.13         |                             —                             |

| Rank | Agent | Elo | Score | Games | Max s | p95 s | Timeouts | Faults |
|---|---|---|---|---|---|---|---|---|
| 1 | mcts-v6:iterations=100000 | +55 | 0.656 | 32 | 1.54 | 1.50 | 0 | 0 |
| 2 | ab2exp:depth=1,max_depth=24,width=7,extra=0,tt_size=50000 | -55 | 0.344 | 32 | 1.53 | 1.50 | 0 | 0 |

Depths below count individual player turns (plies). Means use completed iterations/rollouts.

| Agent | Mean / max tree depth | Mean / max rollout depth | Extra tactical plies | Multi-group turns | Loop cutoffs | Search wall / CPU s |
|---|---|---|---|---|---|---|
| mcts-v6:iterations=100000 | 3.20 / 6 | 5.75 / 6 | 0 | 0 | 0 | 3634.74 / 3598.30 |

Results for mcts-v6:iterations=100000:

| Map | Games | Wins | Draws | Losses | Score |
|---|---|---|---|---|---|
| testmap2 | 8 | 0 | 8 | 0 | 0.500 |
| thetrap | 8 | 7 | 0 | 1 | 0.875 |
| val-large-1290000 | 8 | 5 | 0 | 3 | 0.625 |
| val-medium-1280000 | 8 | 4 | 2 | 2 | 0.625 |
