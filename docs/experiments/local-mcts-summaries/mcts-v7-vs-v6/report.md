COMPLETE: 32/32 games.

Score of the ROW agent against the COLUMN agent (1 = always wins):

|                           | mcts-v7:iterations=100000 | mcts-v6:iterations=100000 |
|---------------------------|---------------------------|---------------------------|
| mcts-v7:iterations=100000 |             —             |         0.33±0.15         |
| mcts-v6:iterations=100000 |         0.67±0.15         |             —             |

| Rank | Agent | Elo | Score | Games | Max s | p95 s | Timeouts | Faults |
|---|---|---|---|---|---|---|---|---|
| 1 | mcts-v6:iterations=100000 | +61 | 0.672 | 32 | 511.43 | 1.50 | 2 | 0 |
| 2 | mcts-v7:iterations=100000 | -61 | 0.328 | 32 | 511.41 | 1.50 | 4 | 0 |

Depths below count individual player turns (plies). Means use completed iterations/rollouts.

| Agent | Mean / max tree depth | Mean / max rollout depth | Extra tactical plies | Multi-group turns | Loop cutoffs | Search wall / CPU s |
|---|---|---|---|---|---|---|
| mcts-v6:iterations=100000 | 3.19 / 6 | 5.77 / 6 | 0 | 0 | 0 | 3589.40 / 2541.50 |
| mcts-v7:iterations=100000 | 3.22 / 6 | 5.77 / 6 | 0 | 0 | 0 | 4601.51 / 2532.30 |

Results for mcts-v7:iterations=100000:

| Map | Games | Wins | Draws | Losses | Score |
|---|---|---|---|---|---|
| testmap2 | 8 | 0 | 4 | 4 | 0.250 |
| thetrap | 8 | 3 | 0 | 5 | 0.375 |
| val-large-1290000 | 8 | 2 | 0 | 6 | 0.250 |
| val-medium-1280000 | 8 | 3 | 1 | 4 | 0.438 |
