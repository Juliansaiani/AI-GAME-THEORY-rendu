COMPLETE: 48/48 games.

Score of the ROW agent against the COLUMN agent (1 = always wins):

|                                                                                                                                                                                                                                                                  | ab2-policy:model='/gpfs/users/abidah/test robot/test robots/.local/models/ab2-policy-2788914.json',model_sha256='6894e052fdfe23fd00d0357dd65bbb39ed0ff0a0edbf166e71eeacfd31894993',depth=1,max_depth=24,width=7,extra=0,tt_size=50000,policy_slots=2,expansion=3 | mcts-v6:iterations=100000 |
|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|---------------------------|
| ab2-policy:model='/gpfs/users/abidah/test robot/test robots/.local/models/ab2-policy-2788914.json',model_sha256='6894e052fdfe23fd00d0357dd65bbb39ed0ff0a0edbf166e71eeacfd31894993',depth=1,max_depth=24,width=7,extra=0,tt_size=50000,policy_slots=2,expansion=3 |                                                                                                                                —                                                                                                                                 |         0.57±0.13         |
| mcts-v6:iterations=100000                                                                                                                                                                                                                                        |                                                                                                                            0.43±0.13                                                                                                                             |             —             |

| Rank | Agent | Elo | Score | Games | Max s | p95 s | Timeouts | Faults |
|---|---|---|---|---|---|---|---|---|
| 1 | ab2-policy:model='/gpfs/users/abidah/test robot/test robots/.local/models/ab2-policy-2788914.json',model_sha256='6894e052fdfe23fd00d0357dd65bbb39ed0ff0a0edbf166e71eeacfd31894993',depth=1,max_depth=24,width=7,extra=0,tt_size=50000,policy_slots=2,expansion=3 | +25 | 0.573 | 48 | 1.55 | 1.50 | 0 | 0 |
| 2 | mcts-v6:iterations=100000 | -25 | 0.427 | 48 | 1.51 | 1.50 | 0 | 0 |

Depths below count individual player turns (plies). Means use completed iterations/rollouts.

| Agent | Mean / max tree depth | Mean / max rollout depth | Extra tactical plies | Multi-group turns | Loop cutoffs | Search wall / CPU s |
|---|---|---|---|---|---|---|
| mcts-v6:iterations=100000 | 3.36 / 7 | 5.67 / 6 | 0 | 0 | 0 | 5746.47 / 5728.18 |

Results for ab2-policy:model='/gpfs/users/abidah/test robot/test robots/.local/models/ab2-policy-2788914.json',model_sha256='6894e052fdfe23fd00d0357dd65bbb39ed0ff0a0edbf166e71eeacfd31894993',depth=1,max_depth=24,width=7,extra=0,tt_size=50000,policy_slots=2,expansion=3:

| Map | Games | Wins | Draws | Losses | Score |
|---|---|---|---|---|---|
| asymmetric-large-20270120250000 | 4 | 2 | 1 | 1 | 0.625 |
| asymmetric-large-20270120250001 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-medium-20270120150000 | 4 | 3 | 0 | 1 | 0.750 |
| asymmetric-medium-20270120150001 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-small-20270120050000 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-small-20270120050001 | 4 | 1 | 0 | 3 | 0.250 |
| symmetric-large-20270120200000 | 4 | 3 | 0 | 1 | 0.750 |
| symmetric-large-20270120200001 | 4 | 3 | 0 | 1 | 0.750 |
| symmetric-medium-20270120100000 | 4 | 1 | 0 | 3 | 0.250 |
| symmetric-medium-20270120100001 | 4 | 3 | 0 | 1 | 0.750 |
| symmetric-small-20270120000000 | 4 | 0 | 4 | 0 | 0.500 |
| symmetric-small-20270120000001 | 4 | 2 | 2 | 0 | 0.750 |
