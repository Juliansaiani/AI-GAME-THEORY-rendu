COMPLETE: 32/32 games.

Score of the ROW agent against the COLUMN agent (1 = always wins):

|                           | mcts-v2:iterations=100000 | mcts-v1:iterations=100000 |
|---------------------------|---------------------------|---------------------------|
| mcts-v2:iterations=100000 |             —             |         0.30±0.16         |
| mcts-v1:iterations=100000 |         0.70±0.16         |             —             |

| Rank | Agent | Elo | Score | Games | Max s | p95 s | Timeouts | Faults |
|---|---|---|---|---|---|---|---|---|
| 1 | mcts-v1:iterations=100000 | +74 | 0.703 | 32 | 96.33 | 1.50 | 1 | 0 |
| 2 | mcts-v2:iterations=100000 | -74 | 0.297 | 32 | 916.29 | 1.50 | 3 | 0 |

Depths below count individual player turns (plies). Means use completed iterations/rollouts.

| Agent | Mean / max tree depth | Mean / max rollout depth | Extra tactical plies | Multi-group turns | Loop cutoffs | Search wall / CPU s |
|---|---|---|---|---|---|---|
| mcts-v1:iterations=100000 | 2.98 / 6 | 5.76 / 6 | 0 | 0 | 0 | 2923.89 / 2767.89 |
| mcts-v2:iterations=100000 | 2.63 / 7 | 9.96 / 16 | 80254 | 3664085 | 194 | 4748.87 / 2764.59 |

Results for mcts-v2:iterations=100000:

| Map | Games | Wins | Draws | Losses | Score |
|---|---|---|---|---|---|
| testmap2 | 8 | 3 | 0 | 5 | 0.375 |
| thetrap | 8 | 2 | 0 | 6 | 0.250 |
| val-large-1290000 | 8 | 2 | 1 | 5 | 0.312 |
| val-medium-1280000 | 8 | 2 | 0 | 6 | 0.250 |
