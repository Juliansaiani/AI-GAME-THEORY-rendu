COMPLETE: 32/32 games.

Score of the ROW agent against the COLUMN agent (1 = always wins):

|                           | mcts-v6:iterations=100000 | mcts-v5:iterations=100000 |
|---------------------------|---------------------------|---------------------------|
| mcts-v6:iterations=100000 |             —             |         0.56±0.16         |
| mcts-v5:iterations=100000 |         0.44±0.16         |             —             |

| Rank | Agent | Elo | Score | Games | Max s | p95 s | Timeouts | Faults |
|---|---|---|---|---|---|---|---|---|
| 1 | mcts-v6:iterations=100000 | +21 | 0.562 | 32 | 1.53 | 1.50 | 0 | 0 |
| 2 | mcts-v5:iterations=100000 | -21 | 0.438 | 32 | 1.52 | 1.50 | 0 | 0 |

Depths below count individual player turns (plies). Means use completed iterations/rollouts.

| Agent | Mean / max tree depth | Mean / max rollout depth | Extra tactical plies | Multi-group turns | Loop cutoffs | Search wall / CPU s |
|---|---|---|---|---|---|---|
| mcts-v6:iterations=100000 | 3.28 / 6 | 5.77 / 6 | 0 | 0 | 0 | 2796.14 / 2755.66 |
| mcts-v5:iterations=100000 | 3.26 / 7 | 5.77 / 6 | 0 | 0 | 0 | 2796.08 / 2755.09 |

Results for mcts-v6:iterations=100000:

| Map | Games | Wins | Draws | Losses | Score |
|---|---|---|---|---|---|
| testmap2 | 8 | 2 | 4 | 2 | 0.500 |
| thetrap | 8 | 4 | 0 | 4 | 0.500 |
| val-large-1290000 | 8 | 4 | 0 | 4 | 0.500 |
| val-medium-1280000 | 8 | 6 | 0 | 2 | 0.750 |
