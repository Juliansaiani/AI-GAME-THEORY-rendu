COMPLETE: 48/48 games.

Score of the ROW agent against the COLUMN agent (1 = always wins):

|                                                                                                                                                                                                                              | mcts-v6-value-fast:model='/gpfs/users/abidah/test robot/test robots/.local/models/v6-value-night-2784267.json',model_sha256='b20e41be6cfb710a222227f50bd605bd3692b2c68439aabb581e39e3f0bb264e',weight=0.25,iterations=100000 | mcts-v6:iterations=100000 |
|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|---------------------------|
| mcts-v6-value-fast:model='/gpfs/users/abidah/test robot/test robots/.local/models/v6-value-night-2784267.json',model_sha256='b20e41be6cfb710a222227f50bd605bd3692b2c68439aabb581e39e3f0bb264e',weight=0.25,iterations=100000 |                                                                                                              —                                                                                                               |         0.54±0.14         |
| mcts-v6:iterations=100000                                                                                                                                                                                                    |                                                                                                          0.46±0.14                                                                                                           |             —             |

| Rank | Agent | Elo | Score | Games | Max s | p95 s | Timeouts | Faults |
|---|---|---|---|---|---|---|---|---|
| 1 | mcts-v6-value-fast:model='/gpfs/users/abidah/test robot/test robots/.local/models/v6-value-night-2784267.json',model_sha256='b20e41be6cfb710a222227f50bd605bd3692b2c68439aabb581e39e3f0bb264e',weight=0.25,iterations=100000 | +14 | 0.542 | 48 | 1.51 | 1.50 | 0 | 0 |
| 2 | mcts-v6:iterations=100000 | -14 | 0.458 | 48 | 1.51 | 1.50 | 0 | 0 |

Depths below count individual player turns (plies). Means use completed iterations/rollouts.

| Agent | Mean / max tree depth | Mean / max rollout depth | Extra tactical plies | Multi-group turns | Loop cutoffs | Search wall / CPU s |
|---|---|---|---|---|---|---|
| mcts-v6-value-fast:model='/gpfs/users/abidah/test robot/test robots/.local/models/v6-value-night-2784267.json',model_sha256='b20e41be6cfb710a222227f50bd605bd3692b2c68439aabb581e39e3f0bb264e',weight=0.25,iterations=100000 | 2.75 / 6 | 5.74 / 6 | 0 | 0 | 0 | 4399.56 / 4384.23 |
| mcts-v6:iterations=100000 | 2.81 / 6 | 5.73 / 6 | 0 | 0 | 0 | 4399.45 / 4384.52 |

Results for mcts-v6-value-fast:model='/gpfs/users/abidah/test robot/test robots/.local/models/v6-value-night-2784267.json',model_sha256='b20e41be6cfb710a222227f50bd605bd3692b2c68439aabb581e39e3f0bb264e',weight=0.25,iterations=100000:

| Map | Games | Wins | Draws | Losses | Score |
|---|---|---|---|---|---|
| asymmetric-large-20261224250000 | 4 | 3 | 0 | 1 | 0.750 |
| asymmetric-large-20261224250001 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-medium-20261224150000 | 4 | 3 | 0 | 1 | 0.750 |
| asymmetric-medium-20261224150001 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-small-20261224050000 | 4 | 3 | 0 | 1 | 0.750 |
| asymmetric-small-20261224050001 | 4 | 3 | 0 | 1 | 0.750 |
| symmetric-large-20261224200000 | 4 | 4 | 0 | 0 | 1.000 |
| symmetric-large-20261224200001 | 4 | 0 | 0 | 4 | 0.000 |
| symmetric-medium-20261224100000 | 4 | 0 | 0 | 4 | 0.000 |
| symmetric-medium-20261224100001 | 4 | 2 | 0 | 2 | 0.500 |
| symmetric-small-20261224000000 | 4 | 2 | 0 | 2 | 0.500 |
| symmetric-small-20261224000001 | 4 | 2 | 0 | 2 | 0.500 |
