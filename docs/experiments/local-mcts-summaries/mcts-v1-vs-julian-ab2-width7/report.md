COMPLETE: 32/32 games.

Score of the ROW agent against the COLUMN agent (1 = always wins):

|                                                           | mcts-v1:iterations=100000 | ab2exp:depth=1,max_depth=24,width=7,extra=0,tt_size=50000 |
|-----------------------------------------------------------|---------------------------|-----------------------------------------------------------|
| mcts-v1:iterations=100000                                 |             —             |                         0.45±0.15                         |
| ab2exp:depth=1,max_depth=24,width=7,extra=0,tt_size=50000 |         0.55±0.15         |                             —                             |

| Rank | Agent | Elo | Score | Games | Max s | p95 s | Timeouts | Faults |
|---|---|---|---|---|---|---|---|---|
| 1 | ab2exp:depth=1,max_depth=24,width=7,extra=0,tt_size=50000 | +16 | 0.547 | 32 | 1.53 | 1.50 | 0 | 0 |
| 2 | mcts-v1:iterations=100000 | -16 | 0.453 | 32 | 1.51 | 1.50 | 0 | 0 |

Depths below count individual player turns (plies). Means use completed iterations/rollouts.

| Agent | Mean / max tree depth | Mean / max rollout depth | Extra tactical plies | Multi-group turns | Loop cutoffs | Search wall / CPU s |
|---|---|---|---|---|---|---|
| mcts-v1:iterations=100000 | 3.37 / 7 | 5.75 / 6 | 0 | 0 | 0 | 3306.07 / 3281.58 |

Results for mcts-v1:iterations=100000:

| Map | Games | Wins | Draws | Losses | Score |
|---|---|---|---|---|---|
| testmap2 | 8 | 0 | 2 | 6 | 0.125 |
| thetrap | 8 | 5 | 0 | 3 | 0.625 |
| val-large-1290000 | 8 | 4 | 0 | 4 | 0.500 |
| val-medium-1280000 | 8 | 2 | 5 | 1 | 0.562 |
