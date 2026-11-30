COMPLETE: 96/96 games.

Score of the ROW agent against the COLUMN agent (1 = always wins):

|                                                                                                                                                                                                                              | ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000 | mcts-v6-value-fast:model='/gpfs/users/abidah/test robot/test robots/.local/models/v6-value-night-2784267.json',model_sha256='b20e41be6cfb710a222227f50bd605bd3692b2c68439aabb581e39e3f0bb264e',weight=0.25,iterations=100000 |
|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|----------------------------------------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000                                                                                                                                                               |                               —                                |                                                                                                          0.71±0.09                                                                                                           |
| mcts-v6-value-fast:model='/gpfs/users/abidah/test robot/test robots/.local/models/v6-value-night-2784267.json',model_sha256='b20e41be6cfb710a222227f50bd605bd3692b2c68439aabb581e39e3f0bb264e',weight=0.25,iterations=100000 |                           0.29±0.09                            |                                                                                                              —                                                                                                               |

| Rank | Agent | Elo | Score | Games | Max s | p95 s | Timeouts | Faults |
|---|---|---|---|---|---|---|---|---|
| 1 | ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000 | +77 | 0.708 | 96 | 1.56 | 1.50 | 0 | 0 |
| 2 | mcts-v6-value-fast:model='/gpfs/users/abidah/test robot/test robots/.local/models/v6-value-night-2784267.json',model_sha256='b20e41be6cfb710a222227f50bd605bd3692b2c68439aabb581e39e3f0bb264e',weight=0.25,iterations=100000 | -77 | 0.292 | 96 | 1.51 | 1.50 | 0 | 0 |

Depths below count individual player turns (plies). Means use completed iterations/rollouts.

| Agent | Mean / max tree depth | Mean / max rollout depth | Extra tactical plies | Multi-group turns | Loop cutoffs | Search wall / CPU s |
|---|---|---|---|---|---|---|
| mcts-v6-value-fast:model='/gpfs/users/abidah/test robot/test robots/.local/models/v6-value-night-2784267.json',model_sha256='b20e41be6cfb710a222227f50bd605bd3692b2c68439aabb581e39e3f0bb264e',weight=0.25,iterations=100000 | 2.98 / 7 | 5.54 / 6 | 0 | 0 | 0 | 10835.87 / 10797.37 |

Results for ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000:

| Map | Games | Wins | Draws | Losses | Score |
|---|---|---|---|---|---|
| asymmetric-large-20270301250000 | 4 | 3 | 0 | 1 | 0.750 |
| asymmetric-large-20270301250001 | 4 | 3 | 0 | 1 | 0.750 |
| asymmetric-large-20270301250002 | 4 | 0 | 0 | 4 | 0.000 |
| asymmetric-large-20270301250003 | 4 | 3 | 0 | 1 | 0.750 |
| asymmetric-medium-20270301150000 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-medium-20270301150001 | 4 | 3 | 0 | 1 | 0.750 |
| asymmetric-medium-20270301150002 | 4 | 3 | 0 | 1 | 0.750 |
| asymmetric-medium-20270301150003 | 4 | 4 | 0 | 0 | 1.000 |
| asymmetric-small-20270301050000 | 4 | 3 | 0 | 1 | 0.750 |
| asymmetric-small-20270301050001 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-small-20270301050002 | 4 | 3 | 0 | 1 | 0.750 |
| asymmetric-small-20270301050003 | 4 | 4 | 0 | 0 | 1.000 |
| symmetric-large-20270301200000 | 4 | 3 | 1 | 0 | 0.875 |
| symmetric-large-20270301200001 | 4 | 4 | 0 | 0 | 1.000 |
| symmetric-large-20270301200002 | 4 | 3 | 0 | 1 | 0.750 |
| symmetric-large-20270301200003 | 4 | 3 | 0 | 1 | 0.750 |
| symmetric-medium-20270301100000 | 4 | 3 | 0 | 1 | 0.750 |
| symmetric-medium-20270301100001 | 4 | 2 | 0 | 2 | 0.500 |
| symmetric-medium-20270301100002 | 4 | 4 | 0 | 0 | 1.000 |
| symmetric-medium-20270301100003 | 4 | 2 | 0 | 2 | 0.500 |
| symmetric-small-20270301000000 | 4 | 2 | 0 | 2 | 0.500 |
| symmetric-small-20270301000001 | 4 | 3 | 1 | 0 | 0.875 |
| symmetric-small-20270301000002 | 4 | 1 | 0 | 3 | 0.250 |
| symmetric-small-20270301000003 | 4 | 4 | 0 | 0 | 1.000 |
