COMPLETE: 72/72 games.

Score of the ROW agent against the COLUMN agent (1 = always wins):

|                           | mcts-v5:iterations=100000 | mcts-v6:iterations=100000 |
|---------------------------|---------------------------|---------------------------|
| mcts-v5:iterations=100000 |             —             |         0.51±0.11         |
| mcts-v6:iterations=100000 |         0.49±0.11         |             —             |

| Rank | Agent | Elo | Score | Games | Max s | p95 s | Timeouts | Faults |
|---|---|---|---|---|---|---|---|---|
| 1 | mcts-v5:iterations=100000 | +5 | 0.514 | 72 | 1.51 | 1.50 | 0 | 0 |
| 2 | mcts-v6:iterations=100000 | -5 | 0.486 | 72 | 1.52 | 1.50 | 0 | 0 |

Depths below count individual player turns (plies). Means use completed iterations/rollouts.

| Agent | Mean / max tree depth | Mean / max rollout depth | Extra tactical plies | Multi-group turns | Loop cutoffs | Search wall / CPU s |
|---|---|---|---|---|---|---|
| mcts-v5:iterations=100000 | 3.06 / 7 | 5.74 / 6 | 0 | 0 | 0 | 5373.06 / 5353.71 |
| mcts-v6:iterations=100000 | 3.08 / 6 | 5.73 / 6 | 0 | 0 | 0 | 5364.05 / 5344.52 |

Results for mcts-v5:iterations=100000:

| Map | Games | Wins | Draws | Losses | Score |
|---|---|---|---|---|---|
| train-large-202611290000 | 4 | 1 | 0 | 3 | 0.250 |
| train-large-202611290001 | 4 | 3 | 0 | 1 | 0.750 |
| train-large-202611290002 | 4 | 0 | 0 | 4 | 0.000 |
| train-large-202611290003 | 4 | 4 | 0 | 0 | 1.000 |
| train-large-202611290004 | 4 | 1 | 2 | 1 | 0.500 |
| train-large-202611290005 | 4 | 0 | 4 | 0 | 0.500 |
| train-medium-202611290000 | 4 | 2 | 1 | 1 | 0.625 |
| train-medium-202611290001 | 4 | 2 | 0 | 2 | 0.500 |
| train-medium-202611290002 | 4 | 0 | 2 | 2 | 0.250 |
| train-medium-202611290003 | 4 | 2 | 0 | 2 | 0.500 |
| train-medium-202611290004 | 4 | 2 | 0 | 2 | 0.500 |
| train-medium-202611290005 | 4 | 2 | 0 | 2 | 0.500 |
| train-small-202611290000 | 4 | 2 | 1 | 1 | 0.625 |
| train-small-202611290001 | 4 | 0 | 0 | 4 | 0.000 |
| train-small-202611290002 | 4 | 2 | 0 | 2 | 0.500 |
| train-small-202611290003 | 4 | 2 | 0 | 2 | 0.500 |
| train-small-202611290004 | 4 | 4 | 0 | 0 | 1.000 |
| train-small-202611290005 | 4 | 3 | 0 | 1 | 0.750 |
