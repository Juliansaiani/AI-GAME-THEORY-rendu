# AB2 width experiment

Selection scores: win = 1, draw = 0.5, loss = 0.

| Width | vs AB2 | vs V6 | Original AB2 vs V6 | Qualifies |
|---:|---:|---:|---:|---|
| 5 | 0.448 | 0.438 | 0.479 | False |
| 10 | 0.521 | 0.510 | 0.479 | True |
| 14 | 0.458 | 0.573 | 0.479 | False |

Selected width: **10**. Fresh-map holdout:

| Pair | Status | Candidate score |
|---|---|---:|
| width 10 vs ab2 | complete (48 games) | 0.469 |
| width 10 vs v6 | complete (48 games) | 0.531 |
| width 7 vs v6 | complete (48 games) | 0.573 |

Screening and holdout use distinct generated maps. Exact duplicates are checked; related maps can remain similar.
Asymmetric maps are stress tests; tournament distribution is unknown.
Four games on each map are correlated. Small score changes do not establish superiority.
The move limit and 200-ply simulator cap should be checked on the real tournament server.
