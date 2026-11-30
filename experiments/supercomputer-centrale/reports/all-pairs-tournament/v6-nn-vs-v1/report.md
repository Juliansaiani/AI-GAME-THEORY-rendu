COMPLETE: 96/96 games.

Score of the ROW agent against the COLUMN agent (1 = always wins):

|                                                                                                                                                                                                                              | mcts-v6-value-fast:model='/gpfs/users/abidah/test robot/test robots/.local/models/v6-value-night-2784267.json',model_sha256='b20e41be6cfb710a222227f50bd605bd3692b2c68439aabb581e39e3f0bb264e',weight=0.25,iterations=100000 | mcts-v1:iterations=100000 |
|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|---------------------------|
| mcts-v6-value-fast:model='/gpfs/users/abidah/test robot/test robots/.local/models/v6-value-night-2784267.json',model_sha256='b20e41be6cfb710a222227f50bd605bd3692b2c68439aabb581e39e3f0bb264e',weight=0.25,iterations=100000 |                                                                                                              —                                                                                                               |         0.47±0.10         |
| mcts-v1:iterations=100000                                                                                                                                                                                                    |                                                                                                          0.53±0.10                                                                                                           |             —             |

| Rank | Agent | Elo | Score | Games | Max s | p95 s | Timeouts | Faults |
|---|---|---|---|---|---|---|---|---|
| 1 | mcts-v1:iterations=100000 | +9 | 0.526 | 96 | 1.52 | 1.50 | 0 | 0 |
| 2 | mcts-v6-value-fast:model='/gpfs/users/abidah/test robot/test robots/.local/models/v6-value-night-2784267.json',model_sha256='b20e41be6cfb710a222227f50bd605bd3692b2c68439aabb581e39e3f0bb264e',weight=0.25,iterations=100000 | -9 | 0.474 | 96 | 1.52 | 1.50 | 0 | 0 |

Depths below count individual player turns (plies). Means use completed iterations/rollouts.

| Agent | Mean / max tree depth | Mean / max rollout depth | Extra tactical plies | Multi-group turns | Loop cutoffs | Search wall / CPU s |
|---|---|---|---|---|---|---|
| mcts-v1:iterations=100000 | 2.61 / 7 | 5.71 / 6 | 0 | 0 | 0 | 6973.55 / 6948.76 |
| mcts-v6-value-fast:model='/gpfs/users/abidah/test robot/test robots/.local/models/v6-value-night-2784267.json',model_sha256='b20e41be6cfb710a222227f50bd605bd3692b2c68439aabb581e39e3f0bb264e',weight=0.25,iterations=100000 | 2.58 / 6 | 5.69 / 6 | 0 | 0 | 0 | 6970.37 / 6944.86 |

Results for mcts-v6-value-fast:model='/gpfs/users/abidah/test robot/test robots/.local/models/v6-value-night-2784267.json',model_sha256='b20e41be6cfb710a222227f50bd605bd3692b2c68439aabb581e39e3f0bb264e',weight=0.25,iterations=100000:

| Map | Games | Wins | Draws | Losses | Score |
|---|---|---|---|---|---|
| asymmetric-large-20270301250000 | 4 | 1 | 0 | 3 | 0.250 |
| asymmetric-large-20270301250001 | 4 | 2 | 1 | 1 | 0.625 |
| asymmetric-large-20270301250002 | 4 | 1 | 0 | 3 | 0.250 |
| asymmetric-large-20270301250003 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-medium-20270301150000 | 4 | 3 | 0 | 1 | 0.750 |
| asymmetric-medium-20270301150001 | 4 | 1 | 0 | 3 | 0.250 |
| asymmetric-medium-20270301150002 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-medium-20270301150003 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-small-20270301050000 | 4 | 1 | 0 | 3 | 0.250 |
| asymmetric-small-20270301050001 | 4 | 3 | 0 | 1 | 0.750 |
| asymmetric-small-20270301050002 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-small-20270301050003 | 4 | 4 | 0 | 0 | 1.000 |
| symmetric-large-20270301200000 | 4 | 2 | 0 | 2 | 0.500 |
| symmetric-large-20270301200001 | 4 | 2 | 0 | 2 | 0.500 |
| symmetric-large-20270301200002 | 4 | 2 | 0 | 2 | 0.500 |
| symmetric-large-20270301200003 | 4 | 2 | 0 | 2 | 0.500 |
| symmetric-medium-20270301100000 | 4 | 0 | 0 | 4 | 0.000 |
| symmetric-medium-20270301100001 | 4 | 1 | 0 | 3 | 0.250 |
| symmetric-medium-20270301100002 | 4 | 2 | 0 | 2 | 0.500 |
| symmetric-medium-20270301100003 | 4 | 1 | 0 | 3 | 0.250 |
| symmetric-small-20270301000000 | 4 | 2 | 0 | 2 | 0.500 |
| symmetric-small-20270301000001 | 4 | 2 | 0 | 2 | 0.500 |
| symmetric-small-20270301000002 | 4 | 3 | 0 | 1 | 0.750 |
| symmetric-small-20270301000003 | 4 | 2 | 0 | 2 | 0.500 |
