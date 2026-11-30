COMPLETE: 32/32 games.

Score of the ROW agent against the COLUMN agent (1 = always wins):

|                           | mcts-v3:iterations=100000 | mcts-v1:iterations=100000 |
|---------------------------|---------------------------|---------------------------|
| mcts-v3:iterations=100000 |             —             |         0.36±0.16         |
| mcts-v1:iterations=100000 |         0.64±0.16         |             —             |

| Rank | Agent | Elo | Score | Games | Max s | p95 s | Timeouts | Faults |
|---|---|---|---|---|---|---|---|---|
| 1 | mcts-v1:iterations=100000 | +49 | 0.641 | 32 | 5.36 | 1.50 | 2 | 0 |
| 2 | mcts-v3:iterations=100000 | -49 | 0.359 | 32 | 176.47 | 1.50 | 2 | 0 |

Depths below count individual player turns (plies). Means use completed iterations/rollouts.

| Agent | Mean / max tree depth | Mean / max rollout depth | Extra tactical plies | Multi-group turns | Loop cutoffs | Search wall / CPU s |
|---|---|---|---|---|---|---|
| mcts-v1:iterations=100000 | 3.08 / 7 | 5.74 / 6 | 0 | 0 | 0 | 2728.72 / 2675.73 |
| mcts-v3:iterations=100000 | 2.95 / 7 | 5.55 / 6 | 0 | 3039703 | 0 | 3063.42 / 2668.77 |

Results for mcts-v3:iterations=100000:

| Map | Games | Wins | Draws | Losses | Score |
|---|---|---|---|---|---|
| testmap2 | 8 | 1 | 0 | 7 | 0.125 |
| thetrap | 8 | 4 | 0 | 4 | 0.500 |
| val-large-1290000 | 8 | 4 | 1 | 3 | 0.562 |
| val-medium-1280000 | 8 | 2 | 0 | 6 | 0.250 |
