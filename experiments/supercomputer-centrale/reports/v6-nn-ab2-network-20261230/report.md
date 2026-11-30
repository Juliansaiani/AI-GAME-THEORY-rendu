COMPLETE: 96/96 games.

Score of the ROW agent against the COLUMN agent (1 = always wins):

|                                                                                                                                                                                                                              | mcts-v6-value-fast:model='/gpfs/users/abidah/test robot/test robots/.local/models/v6-value-night-2784267.json',model_sha256='b20e41be6cfb710a222227f50bd605bd3692b2c68439aabb581e39e3f0bb264e',weight=0.25,iterations=100000 | ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000 |
|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|----------------------------------------------------------------|
| mcts-v6-value-fast:model='/gpfs/users/abidah/test robot/test robots/.local/models/v6-value-night-2784267.json',model_sha256='b20e41be6cfb710a222227f50bd605bd3692b2c68439aabb581e39e3f0bb264e',weight=0.25,iterations=100000 |                                                                                                              —                                                                                                               |                           0.42±0.10                            |
| ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000                                                                                                                                                               |                                                                                                          0.58±0.10                                                                                                           |                               —                                |

| Rank | Agent | Elo | Score | Games | Max s | p95 s | Timeouts | Faults |
|---|---|---|---|---|---|---|---|---|
| 1 | ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000 | +29 | 0.583 | 96 | 1.57 | 1.50 | 0 | 0 |
| 2 | mcts-v6-value-fast:model='/gpfs/users/abidah/test robot/test robots/.local/models/v6-value-night-2784267.json',model_sha256='b20e41be6cfb710a222227f50bd605bd3692b2c68439aabb581e39e3f0bb264e',weight=0.25,iterations=100000 | -29 | 0.417 | 96 | 1.52 | 1.50 | 0 | 0 |

Depths below count individual player turns (plies). Means use completed iterations/rollouts.

| Agent | Mean / max tree depth | Mean / max rollout depth | Extra tactical plies | Multi-group turns | Loop cutoffs | Search wall / CPU s |
|---|---|---|---|---|---|---|
| mcts-v6-value-fast:model='/gpfs/users/abidah/test robot/test robots/.local/models/v6-value-night-2784267.json',model_sha256='b20e41be6cfb710a222227f50bd605bd3692b2c68439aabb581e39e3f0bb264e',weight=0.25,iterations=100000 | 3.00 / 7 | 5.58 / 6 | 0 | 0 | 0 | 10159.46 / 10113.39 |

Results for mcts-v6-value-fast:model='/gpfs/users/abidah/test robot/test robots/.local/models/v6-value-night-2784267.json',model_sha256='b20e41be6cfb710a222227f50bd605bd3692b2c68439aabb581e39e3f0bb264e',weight=0.25,iterations=100000:

| Map | Games | Wins | Draws | Losses | Score |
|---|---|---|---|---|---|
| asymmetric-large-20261230250000 | 4 | 0 | 0 | 4 | 0.000 |
| asymmetric-large-20261230250001 | 4 | 1 | 0 | 3 | 0.250 |
| asymmetric-large-20261230250002 | 4 | 3 | 0 | 1 | 0.750 |
| asymmetric-large-20261230250003 | 4 | 3 | 0 | 1 | 0.750 |
| asymmetric-medium-20261230150000 | 4 | 1 | 0 | 3 | 0.250 |
| asymmetric-medium-20261230150001 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-medium-20261230150002 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-medium-20261230150003 | 4 | 0 | 0 | 4 | 0.000 |
| asymmetric-small-20261230050000 | 4 | 4 | 0 | 0 | 1.000 |
| asymmetric-small-20261230050001 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-small-20261230050002 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-small-20261230050003 | 4 | 2 | 0 | 2 | 0.500 |
| symmetric-large-20261230200000 | 4 | 0 | 0 | 4 | 0.000 |
| symmetric-large-20261230200001 | 4 | 0 | 0 | 4 | 0.000 |
| symmetric-large-20261230200002 | 4 | 0 | 0 | 4 | 0.000 |
| symmetric-large-20261230200003 | 4 | 1 | 0 | 3 | 0.250 |
| symmetric-medium-20261230100000 | 4 | 2 | 0 | 2 | 0.500 |
| symmetric-medium-20261230100001 | 4 | 4 | 0 | 0 | 1.000 |
| symmetric-medium-20261230100002 | 4 | 3 | 0 | 1 | 0.750 |
| symmetric-medium-20261230100003 | 4 | 1 | 0 | 3 | 0.250 |
| symmetric-small-20261230000000 | 4 | 3 | 0 | 1 | 0.750 |
| symmetric-small-20261230000001 | 4 | 1 | 0 | 3 | 0.250 |
| symmetric-small-20261230000002 | 4 | 1 | 2 | 1 | 0.500 |
| symmetric-small-20261230000003 | 4 | 1 | 0 | 3 | 0.250 |
