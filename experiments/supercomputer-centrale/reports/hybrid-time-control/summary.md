# Hybrid MCTS versus time-only AB2 control

First-agent scores: win 1, draw 0.5, loss 0.

| Condition | Games | Wins | Draws | Losses | Score | Mean depth | Mean wait | Mean MCTS |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| hybrid-v6 | 48 | 26 | 10 | 12 | 0.646 | 9.95 | 0.000s | 0.225s |
| time-only-v6 | 48 | 28 | 9 | 11 | 0.677 | 10.05 | 0.225s | 0.000s |
| full-v6 | 48 | 23 | 11 | 14 | 0.594 | 10.81 | 0.000s | 0.000s |
| hybrid-ab2 | 48 | 14 | 22 | 12 | 0.521 | 12.33 | 0.000s | 0.225s |
| time-only-ab2 | 48 | 10 | 26 | 12 | 0.479 | 12.68 | 0.225s | 0.000s |

The time-only control waits before running unmodified AB2; it approximates the MCTS wall-time cost,
but not its CPU use or per-decision duration. Scores use matched boards, roles and seeds;
game trajectories can differ and four results per map are correlated.
Asymmetric layouts are stress tests, not verified samples of tournament maps.
A novel proposal counter may include interrupted iterations and does not establish causality.
