COMPLETE: 96/96 games.

Score of the ROW agent against the COLUMN agent (1 = always wins):

|                                                                                                                                                                                                                                                                  | ab2-policy:model='/gpfs/users/abidah/test robot/test robots/.local/models/ab2-policy-2788914.json',model_sha256='6894e052fdfe23fd00d0357dd65bbb39ed0ff0a0edbf166e71eeacfd31894993',depth=1,max_depth=24,width=7,extra=0,tt_size=50000,policy_slots=2,expansion=3 | ab2-mcts-proposal:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,mcts_fraction=0.15,mcts_max_seconds=0.225 |
|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------|
| ab2-policy:model='/gpfs/users/abidah/test robot/test robots/.local/models/ab2-policy-2788914.json',model_sha256='6894e052fdfe23fd00d0357dd65bbb39ed0ff0a0edbf166e71eeacfd31894993',depth=1,max_depth=24,width=7,extra=0,tt_size=50000,policy_slots=2,expansion=3 |                                                                                                                                —                                                                                                                                 |                                                   0.49±0.07                                                    |
| ab2-mcts-proposal:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,mcts_fraction=0.15,mcts_max_seconds=0.225                                                                                                                                                   |                                                                                                                            0.51±0.07                                                                                                                             |                                                       —                                                        |

| Rank | Agent | Elo | Score | Games | Max s | p95 s | Timeouts | Faults |
|---|---|---|---|---|---|---|---|---|
| 1 | ab2-mcts-proposal:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,mcts_fraction=0.15,mcts_max_seconds=0.225 | +2 | 0.505 | 96 | 1.54 | 1.50 | 0 | 0 |
| 2 | ab2-policy:model='/gpfs/users/abidah/test robot/test robots/.local/models/ab2-policy-2788914.json',model_sha256='6894e052fdfe23fd00d0357dd65bbb39ed0ff0a0edbf166e71eeacfd31894993',depth=1,max_depth=24,width=7,extra=0,tt_size=50000,policy_slots=2,expansion=3 | -2 | 0.495 | 96 | 1.53 | 1.50 | 0 | 0 |

Results for ab2-policy:model='/gpfs/users/abidah/test robot/test robots/.local/models/ab2-policy-2788914.json',model_sha256='6894e052fdfe23fd00d0357dd65bbb39ed0ff0a0edbf166e71eeacfd31894993',depth=1,max_depth=24,width=7,extra=0,tt_size=50000,policy_slots=2,expansion=3:

| Map | Games | Wins | Draws | Losses | Score |
|---|---|---|---|---|---|
| asymmetric-large-20270301250000 | 4 | 1 | 1 | 2 | 0.375 |
| asymmetric-large-20270301250001 | 4 | 3 | 0 | 1 | 0.750 |
| asymmetric-large-20270301250002 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-large-20270301250003 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-medium-20270301150000 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-medium-20270301150001 | 4 | 0 | 4 | 0 | 0.500 |
| asymmetric-medium-20270301150002 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-medium-20270301150003 | 4 | 2 | 2 | 0 | 0.750 |
| asymmetric-small-20270301050000 | 4 | 1 | 1 | 2 | 0.375 |
| asymmetric-small-20270301050001 | 4 | 2 | 0 | 2 | 0.500 |
| asymmetric-small-20270301050002 | 4 | 1 | 2 | 1 | 0.500 |
| asymmetric-small-20270301050003 | 4 | 2 | 0 | 2 | 0.500 |
| symmetric-large-20270301200000 | 4 | 1 | 1 | 2 | 0.375 |
| symmetric-large-20270301200001 | 4 | 0 | 3 | 1 | 0.375 |
| symmetric-large-20270301200002 | 4 | 2 | 1 | 1 | 0.625 |
| symmetric-large-20270301200003 | 4 | 0 | 3 | 1 | 0.375 |
| symmetric-medium-20270301100000 | 4 | 0 | 4 | 0 | 0.500 |
| symmetric-medium-20270301100001 | 4 | 1 | 3 | 0 | 0.625 |
| symmetric-medium-20270301100002 | 4 | 0 | 4 | 0 | 0.500 |
| symmetric-medium-20270301100003 | 4 | 1 | 0 | 3 | 0.250 |
| symmetric-small-20270301000000 | 4 | 0 | 4 | 0 | 0.500 |
| symmetric-small-20270301000001 | 4 | 0 | 4 | 0 | 0.500 |
| symmetric-small-20270301000002 | 4 | 0 | 4 | 0 | 0.500 |
| symmetric-small-20270301000003 | 4 | 0 | 4 | 0 | 0.500 |
