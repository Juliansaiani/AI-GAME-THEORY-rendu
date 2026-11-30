COMPLETE: 32/32 games.

Score of the ROW agent against the COLUMN agent (1 = always wins):

|                                              | mcts-v4:tune_rollout=False,iterations=100000 | mcts-v1:iterations=100000 |
|----------------------------------------------|----------------------------------------------|---------------------------|
| mcts-v4:tune_rollout=False,iterations=100000 |                      —                       |         0.42±0.17         |
| mcts-v1:iterations=100000                    |                  0.58±0.17                   |             —             |

| Rank | Agent | Elo | Score | Games | Max s | p95 s | Timeouts | Faults |
|---|---|---|---|---|---|---|---|---|
| 1 | mcts-v1:iterations=100000 | +27 | 0.578 | 32 | 6410.58 | 1.50 | 1 | 0 |
| 2 | mcts-v4:tune_rollout=False,iterations=100000 | -27 | 0.422 | 32 | 6410.37 | 1.50 | 1 | 0 |

Depths below count individual player turns (plies). Means use completed iterations/rollouts.

| Agent | Mean / max tree depth | Mean / max rollout depth | Extra tactical plies | Multi-group turns | Loop cutoffs | Search wall / CPU s |
|---|---|---|---|---|---|---|
| mcts-v1:iterations=100000 | 3.26 / 8 | 5.77 / 6 | 0 | 0 | 0 | 9286.19 / 2837.52 |
| mcts-v4:tune_rollout=False,iterations=100000 | 3.28 / 8 | 5.78 / 6 | 0 | 0 | 0 | 9285.93 / 2839.00 |

Results for mcts-v4:tune_rollout=False,iterations=100000:

| Map | Games | Wins | Draws | Losses | Score |
|---|---|---|---|---|---|
| testmap2 | 8 | 3 | 0 | 5 | 0.375 |
| thetrap | 8 | 4 | 0 | 4 | 0.500 |
| val-large-1290000 | 8 | 2 | 0 | 6 | 0.250 |
| val-medium-1280000 | 8 | 4 | 1 | 3 | 0.562 |
