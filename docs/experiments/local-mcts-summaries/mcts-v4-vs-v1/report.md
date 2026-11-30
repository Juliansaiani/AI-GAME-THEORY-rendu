COMPLETE: 32/32 games.

Score of the ROW agent against the COLUMN agent (1 = always wins):

|                           | mcts-v4:iterations=100000 | mcts-v1:iterations=100000 |
|---------------------------|---------------------------|---------------------------|
| mcts-v4:iterations=100000 |             —             |         0.45±0.17         |
| mcts-v1:iterations=100000 |         0.55±0.17         |             —             |

| Rank | Agent | Elo | Score | Games | Max s | p95 s | Timeouts | Faults |
|---|---|---|---|---|---|---|---|---|
| 1 | mcts-v1:iterations=100000 | +16 | 0.547 | 32 | 1.52 | 1.50 | 0 | 0 |
| 2 | mcts-v4:iterations=100000 | -16 | 0.453 | 32 | 1.51 | 1.50 | 0 | 0 |

Depths below count individual player turns (plies). Means use completed iterations/rollouts.

| Agent | Mean / max tree depth | Mean / max rollout depth | Extra tactical plies | Multi-group turns | Loop cutoffs | Search wall / CPU s |
|---|---|---|---|---|---|---|
| mcts-v1:iterations=100000 | 3.24 / 7 | 5.77 / 6 | 0 | 0 | 0 | 2865.05 / 2838.34 |
| mcts-v4:iterations=100000 | 3.27 / 8 | 3.93 / 10 | 0 | 0 | 0 | 2863.58 / 2833.98 |

Results for mcts-v4:iterations=100000:

| Map | Games | Wins | Draws | Losses | Score |
|---|---|---|---|---|---|
| testmap2 | 8 | 3 | 1 | 4 | 0.438 |
| thetrap | 8 | 3 | 0 | 5 | 0.375 |
| val-large-1290000 | 8 | 3 | 0 | 5 | 0.375 |
| val-medium-1280000 | 8 | 5 | 0 | 3 | 0.625 |
