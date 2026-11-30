COMPLETE: 4/4 games.

Score of the ROW agent against the COLUMN agent (1 = always wins):

|                                                                | ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000 | mcts-v6:iterations=100000 |
|----------------------------------------------------------------|----------------------------------------------------------------|---------------------------|
| ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000 |                               —                                |         0.25±0.42         |
| mcts-v6:iterations=100000                                      |                           0.75±0.42                            |             —             |

| Rank | Agent | Elo | Score | Games | Max s | p95 s | Timeouts | Faults |
|---|---|---|---|---|---|---|---|---|
| 1 | mcts-v6:iterations=100000 | +83 | 0.750 | 4 | 0.20 | 0.20 | 0 | 0 |
| 2 | ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000 | -83 | 0.250 | 4 | 0.20 | 0.20 | 0 | 0 |

Depths below count individual player turns (plies). Means use completed iterations/rollouts.

| Agent | Mean / max tree depth | Mean / max rollout depth | Extra tactical plies | Multi-group turns | Loop cutoffs | Search wall / CPU s |
|---|---|---|---|---|---|---|
| mcts-v6:iterations=100000 | 2.44 / 4 | 5.36 / 6 | 0 | 0 | 0 | 5.60 / 5.58 |

Results for ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000:

| Map | Games | Wins | Draws | Losses | Score |
|---|---|---|---|---|---|
| tactics | 4 | 1 | 0 | 3 | 0.250 |
