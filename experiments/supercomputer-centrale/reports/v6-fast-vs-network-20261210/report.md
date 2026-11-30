COMPLETE: 32/32 games.

Score of the ROW agent against the COLUMN agent (1 = always wins):

|                                                                                                                                                                                                                              | mcts-v6-value-fast:model='/gpfs/users/abidah/test robot/test robots/.local/models/v6-value-2782928.json',model_sha256='4df85f71ef45a34ab8e82afaa9b097b219acf36ccda14c210c8cb5fdfbbd3bb9',weight=0.25,iterations=100000 | mcts-v6-value-experiment:model='/gpfs/users/abidah/test robot/test robots/.local/models/v6-value-2782928.json',model_sha256='4df85f71ef45a34ab8e82afaa9b097b219acf36ccda14c210c8cb5fdfbbd3bb9',weight=0.25,iterations=100000 |
|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| mcts-v6-value-fast:model='/gpfs/users/abidah/test robot/test robots/.local/models/v6-value-2782928.json',model_sha256='4df85f71ef45a34ab8e82afaa9b097b219acf36ccda14c210c8cb5fdfbbd3bb9',weight=0.25,iterations=100000       |                                                                                                           —                                                                                                            |                                                                                                          0.38±0.17                                                                                                           |
| mcts-v6-value-experiment:model='/gpfs/users/abidah/test robot/test robots/.local/models/v6-value-2782928.json',model_sha256='4df85f71ef45a34ab8e82afaa9b097b219acf36ccda14c210c8cb5fdfbbd3bb9',weight=0.25,iterations=100000 |                                                                                                       0.62±0.17                                                                                                        |                                                                                                              —                                                                                                               |

| Rank | Agent | Elo | Score | Games | Max s | p95 s | Timeouts | Faults |
|---|---|---|---|---|---|---|---|---|
| 1 | mcts-v6-value-experiment:model='/gpfs/users/abidah/test robot/test robots/.local/models/v6-value-2782928.json',model_sha256='4df85f71ef45a34ab8e82afaa9b097b219acf36ccda14c210c8cb5fdfbbd3bb9',weight=0.25,iterations=100000 | +44 | 0.625 | 32 | 1.51 | 1.50 | 0 | 0 |
| 2 | mcts-v6-value-fast:model='/gpfs/users/abidah/test robot/test robots/.local/models/v6-value-2782928.json',model_sha256='4df85f71ef45a34ab8e82afaa9b097b219acf36ccda14c210c8cb5fdfbbd3bb9',weight=0.25,iterations=100000 | -44 | 0.375 | 32 | 1.51 | 1.50 | 0 | 0 |

Depths below count individual player turns (plies). Means use completed iterations/rollouts.

| Agent | Mean / max tree depth | Mean / max rollout depth | Extra tactical plies | Multi-group turns | Loop cutoffs | Search wall / CPU s |
|---|---|---|---|---|---|---|
| mcts-v6-value-experiment:model='/gpfs/users/abidah/test robot/test robots/.local/models/v6-value-2782928.json',model_sha256='4df85f71ef45a34ab8e82afaa9b097b219acf36ccda14c210c8cb5fdfbbd3bb9',weight=0.25,iterations=100000 | 2.44 / 6 | 5.74 / 6 | 0 | 0 | 0 | 3054.07 / 3045.05 |
| mcts-v6-value-fast:model='/gpfs/users/abidah/test robot/test robots/.local/models/v6-value-2782928.json',model_sha256='4df85f71ef45a34ab8e82afaa9b097b219acf36ccda14c210c8cb5fdfbbd3bb9',weight=0.25,iterations=100000 | 2.50 / 6 | 5.74 / 6 | 0 | 0 | 0 | 3052.44 / 3043.47 |

Results for mcts-v6-value-fast:model='/gpfs/users/abidah/test robot/test robots/.local/models/v6-value-2782928.json',model_sha256='4df85f71ef45a34ab8e82afaa9b097b219acf36ccda14c210c8cb5fdfbbd3bb9',weight=0.25,iterations=100000:

| Map | Games | Wins | Draws | Losses | Score |
|---|---|---|---|---|---|
| test-large-202614100000 | 4 | 1 | 0 | 3 | 0.250 |
| test-large-202614100001 | 4 | 1 | 0 | 3 | 0.250 |
| test-large-202614100002 | 4 | 1 | 0 | 3 | 0.250 |
| test-medium-202614100000 | 4 | 3 | 0 | 1 | 0.750 |
| test-medium-202614100001 | 4 | 1 | 0 | 3 | 0.250 |
| test-medium-202614100002 | 4 | 2 | 0 | 2 | 0.500 |
| test-small-202614100000 | 4 | 2 | 0 | 2 | 0.500 |
| test-small-202614100001 | 4 | 1 | 0 | 3 | 0.250 |
