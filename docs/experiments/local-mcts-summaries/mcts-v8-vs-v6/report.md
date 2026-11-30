COMPLETE: 32/32 games.

Score of the ROW agent against the COLUMN agent (1 = always wins):

|                           | mcts-v8:iterations=100000 | mcts-v6:iterations=100000 |
|---------------------------|---------------------------|---------------------------|
| mcts-v8:iterations=100000 |             —             |         0.38±0.16         |
| mcts-v6:iterations=100000 |         0.62±0.16         |             —             |

| Rank | Agent | Elo | Score | Games | Max s | p95 s | Timeouts | Faults |
|---|---|---|---|---|---|---|---|---|
| 1 | mcts-v6:iterations=100000 | +44 | 0.625 | 32 | 1.52 | 1.50 | 0 | 0 |
| 2 | mcts-v8:iterations=100000 | -44 | 0.375 | 32 | 1.51 | 1.50 | 0 | 0 |

Depths below count individual player turns (plies). Means use completed iterations/rollouts.

| Agent | Mean / max tree depth | Mean / max rollout depth | Extra tactical plies | Multi-group turns | Loop cutoffs | Search wall / CPU s |
|---|---|---|---|---|---|---|
| mcts-v6:iterations=100000 | 3.01 / 6 | 5.73 / 6 | 0 | 0 | 0 | 2592.12 / 2549.66 |
| mcts-v8:iterations=100000 | 3.12 / 7 | 5.74 / 6 | 0 | 0 | 0 | 2587.84 / 2545.19 |

Results for mcts-v8:iterations=100000:

| Map | Games | Wins | Draws | Losses | Score |
|---|---|---|---|---|---|
| testmap2 | 8 | 2 | 2 | 4 | 0.375 |
| thetrap | 8 | 3 | 0 | 5 | 0.375 |
| val-large-1290000 | 8 | 4 | 0 | 4 | 0.500 |
| val-medium-1280000 | 8 | 2 | 0 | 6 | 0.250 |
