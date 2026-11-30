COMPLETE: 32/32 games.

Score of the ROW agent against the COLUMN agent (1 = always wins):

|                                                           | mcts-v5:iterations=100000 | ab2exp:depth=1,max_depth=24,width=7,extra=0,tt_size=50000 |
|-----------------------------------------------------------|---------------------------|-----------------------------------------------------------|
| mcts-v5:iterations=100000                                 |             —             |                         0.58±0.14                         |
| ab2exp:depth=1,max_depth=24,width=7,extra=0,tt_size=50000 |         0.42±0.14         |                             —                             |

| Rank | Agent | Elo | Score | Games | Max s | p95 s | Timeouts | Faults |
|---|---|---|---|---|---|---|---|---|
| 1 | mcts-v5:iterations=100000 | +27 | 0.578 | 32 | 1579.43 | 1.50 | 2 | 0 |
| 2 | ab2exp:depth=1,max_depth=24,width=7,extra=0,tt_size=50000 | -27 | 0.422 | 32 | 1579.43 | 1.50 | 2 | 0 |

Depths below count individual player turns (plies). Means use completed iterations/rollouts.

| Agent | Mean / max tree depth | Mean / max rollout depth | Extra tactical plies | Multi-group turns | Loop cutoffs | Search wall / CPU s |
|---|---|---|---|---|---|---|
| mcts-v5:iterations=100000 | 3.33 / 7 | 5.76 / 6 | 0 | 0 | 0 | 5353.97 / 3334.23 |

Results for mcts-v5:iterations=100000:

| Map | Games | Wins | Draws | Losses | Score |
|---|---|---|---|---|---|
| testmap2 | 8 | 1 | 7 | 0 | 0.562 |
| thetrap | 8 | 6 | 0 | 2 | 0.750 |
| val-large-1290000 | 8 | 3 | 1 | 4 | 0.438 |
| val-medium-1280000 | 8 | 3 | 3 | 2 | 0.562 |
