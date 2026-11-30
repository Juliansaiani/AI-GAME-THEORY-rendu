# Overnight round-robin tournament

Each cell is the row agent score against the column agent (win 1, draw 0.5).
Asterisk means partial; -- means unavailable or invalid.

| Agent | ab2 | v6 | v6-nn | ab2-nn | hybrid | v1 |
|---|---:|---:|---:|---:|---:|---:|
| ab2 | — | 0.651 | 0.708 | 0.495 | 0.438 | 0.682 |
| v6 | 0.349 | — | 0.458 | 0.370 | 0.333 | 0.474 |
| v6-nn | 0.292 | 0.542 | — | 0.297 | 0.333 | 0.474 |
| ab2-nn | 0.505 | 0.630 | 0.703 | — | 0.495 | 0.745 |
| hybrid | 0.562 | 0.667 | 0.667 | 0.505 | — | 0.703 |
| v1 | 0.318 | 0.526 | 0.526 | 0.255 | 0.297 | — |

| Pair | Status | Saved / planned |
|---|---|---:|
| ab2 vs v6 | complete | 96/96 |
| ab2 vs v6-nn | complete | 96/96 |
| ab2 vs ab2-nn | complete | 96/96 |
| ab2 vs hybrid | complete | 96/96 |
| ab2 vs v1 | complete | 96/96 |
| v6 vs v6-nn | complete | 96/96 |
| v6 vs ab2-nn | complete | 96/96 |
| v6 vs hybrid | complete | 96/96 |
| v6 vs v1 | complete | 96/96 |
| v6-nn vs ab2-nn | complete | 96/96 |
| v6-nn vs hybrid | complete | 96/96 |
| v6-nn vs v1 | complete | 96/96 |
| ab2-nn vs hybrid | complete | 96/96 |
| ab2-nn vs v1 | complete | 96/96 |
| hybrid vs v1 | complete | 96/96 |

Each game has two players. Four games per map cover both species and starting sides.
Exact training-map hashes are excluded; related maps may still overlap.
Generated asymmetric maps are stress tests; tournament map distribution is unknown.
Games on the same maps are correlated; small differences may be noise.
The 200-ply simulator scoring and two-second deadline need verification against the tournament server.
