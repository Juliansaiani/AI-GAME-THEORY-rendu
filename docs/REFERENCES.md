# References

| Source | Relevant principle | Implementation |
|---|---|---|
| Strass, TU Dresden (2024), [Playing Games: Alpha-Beta Tree Search](https://iccl.inf.tu-dresden.de/w/images/7/7c/AGT2024-04.pdf) | Iterative deepening, move ordering and transposition tables | `agents/ab_variants.py` |
| Knuth and Moore (1975), [An Analysis of Alpha-Beta Pruning](https://doi.org/10.1016/0004-3702(75)90019-3) | Alpha-beta search and pruning | `Variant.search` |
| Schaeffer (1989), [The history heuristic and alpha-beta search enhancements in practice](https://doi.org/10.1109/34.42858) | History-based move ordering | `Variant.plans` and history updates |
| Ballard (1983), [The *-Minimax Search Procedure for Trees Containing Chance Nodes](https://www.cs.uleth.ca/~benkoczi/3750/data/ballard83-star_alpha_beta.pdf) | Weighted outcomes and chance-node bounds | `Variant.action_value`, AB6 and later risk variants |
| Kocsis and Szepesvári (2006), [Bandit Based Monte-Carlo Planning](https://doi.org/10.1007/11871842_29) | Monte Carlo search and UCT selection | `src/search.py`, MCTS variants |
| Baier and Winands (2015), [MCTS-Minimax Hybrids](https://doi.org/10.1109/TCIAIG.2014.2366555) | Combining Monte Carlo and minimax search | Inspiration for our root-proposal design |

- Combat probabilities follow the course rules. We used Ballard's chance-node search principles for weighted outcomes and bounds, with full search windows for individual outcomes.
- Game-specific settings and corrections are supported by the [comparisons and diagnostics](../results/SUMMARY.md). Earlier-team work and discarded-variant references remain in the Alpha-Beta archive.
- Our [bibliography](references.bib) also covers the learning experiments. Our own measurements are listed in the experiment summary.
