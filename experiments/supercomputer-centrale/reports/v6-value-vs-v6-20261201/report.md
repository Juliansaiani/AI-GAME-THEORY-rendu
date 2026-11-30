COMPLETE: 32/32 games.

Score of the ROW agent against the COLUMN agent (1 = always wins):

|                                                                                                                                                                                                                              | mcts-v6-value-experiment:model='/gpfs/users/abidah/test robot/test robots/.local/models/v6-value-2782928.json',model_sha256='4df85f71ef45a34ab8e82afaa9b097b219acf36ccda14c210c8cb5fdfbbd3bb9',weight=0.25,iterations=100000 | mcts-v6:iterations=100000 |
|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|---------------------------|
| mcts-v6-value-experiment:model='/gpfs/users/abidah/test robot/test robots/.local/models/v6-value-2782928.json',model_sha256='4df85f71ef45a34ab8e82afaa9b097b219acf36ccda14c210c8cb5fdfbbd3bb9',weight=0.25,iterations=100000 |                                                                                                              —                                                                                                               |         0.52±0.17         |
| mcts-v6:iterations=100000                                                                                                                                                                                                    |                                                                                                          0.48±0.17                                                                                                           |             —             |

| Rank | Agent | Elo | Score | Games | Max s | p95 s | Timeouts | Faults |
|---|---|---|---|---|---|---|---|---|
| 1 | mcts-v6-value-experiment:model='/gpfs/users/abidah/test robot/test robots/.local/models/v6-value-2782928.json',model_sha256='4df85f71ef45a34ab8e82afaa9b097b219acf36ccda14c210c8cb5fdfbbd3bb9',weight=0.25,iterations=100000 | +5 | 0.516 | 32 | 1.50 | 1.50 | 0 | 0 |
| 2 | mcts-v6:iterations=100000 | -5 | 0.484 | 32 | 1.51 | 1.50 | 0 | 0 |

Depths below count individual player turns (plies). Means use completed iterations/rollouts.

| Agent | Mean / max tree depth | Mean / max rollout depth | Extra tactical plies | Multi-group turns | Loop cutoffs | Search wall / CPU s |
|---|---|---|---|---|---|---|
| mcts-v6-value-experiment:model='/gpfs/users/abidah/test robot/test robots/.local/models/v6-value-2782928.json',model_sha256='4df85f71ef45a34ab8e82afaa9b097b219acf36ccda14c210c8cb5fdfbbd3bb9',weight=0.25,iterations=100000 | 2.80 / 6 | 5.73 / 6 | 0 | 0 | 0 | 2650.52 / 2642.47 |
| mcts-v6:iterations=100000 | 2.86 / 6 | 5.73 / 6 | 0 | 0 | 0 | 2652.00 / 2644.30 |

Results for mcts-v6-value-experiment:model='/gpfs/users/abidah/test robot/test robots/.local/models/v6-value-2782928.json',model_sha256='4df85f71ef45a34ab8e82afaa9b097b219acf36ccda14c210c8cb5fdfbbd3bb9',weight=0.25,iterations=100000:

| Map | Games | Wins | Draws | Losses | Score |
|---|---|---|---|---|---|
| test-large-202614010000 | 4 | 3 | 0 | 1 | 0.750 |
| test-large-202614010001 | 4 | 2 | 0 | 2 | 0.500 |
| test-large-202614010002 | 4 | 1 | 0 | 3 | 0.250 |
| test-medium-202614010000 | 4 | 2 | 0 | 2 | 0.500 |
| test-medium-202614010001 | 4 | 2 | 0 | 2 | 0.500 |
| test-medium-202614010002 | 4 | 3 | 0 | 1 | 0.750 |
| test-small-202614010000 | 4 | 3 | 0 | 1 | 0.750 |
| test-small-202614010001 | 4 | 0 | 1 | 3 | 0.125 |
