# Architecture

Entry point: `python tournament_bot.py IP PORT`, using the `tournament-hybrid` preset and the common TCP client.

## Decision flow

1. Apply `UPD` and copy the current state for search.
2. MCTS V6 proposes a legal turn using 15% of the remaining budget, capped at 0.225 s.
3. AB2 Controle keeps its root candidates and adds a novel, supported proposal.
4. Search under the shared deadline; retain the last completed iteration or a legal fallback.
5. Validate and send `MOV`. `END` resets the game; `BYE` closes the session.

## Implementation index

| Component | File / symbol |
|---|---|
| Launcher and preset | `tournament_bot.py`, `main.py::main`, `agents/tournament_hybrid.py::TournamentHybrid` |
| TCP protocol | `src/client.py::ClientSocket` |
| State | `src/game.py::GameState`, `Cell`; `src/simulator.py::Position` |
| Candidate turns | `src/candidates.py::generate_candidates`, `turn_score`, `supported_turn` |
| Alpha-beta | `agents/ab_variants.py::Variant.search`, `Variant.plans` |
| Evaluation | `src/evaluation.py::evaluate`, `race_owners`, `win_value`; `Variant.leaf` |
| Chance outcomes | `src/combat.py`; `Variant.action_value`; `agents/ab2_risk.py` |
| Root tie-breaking | `agents/ab2_tie.py::AB2Tie` |
| Risk and isolated groups | `agents/ab2_controle.py::AB2Controle`, `move_risk`, `group_key`, `_plans` |
| MCTS and hybrid | `scripts/mcts_v6/agent.py::EndgameMCTSAgent`; `scripts/ab2/ab2_mcts_hybrid.py::AB2MCTSProposal` |

## Existing variants

| Existing name | CLI identifier | Difference |
|---|---|---|
| AB2 reference | `ab2exp` | Experimental AB2 base; specify width 6 or 7 |
| AB2 TIE | `ab2tie` | Root tie-breaking using board history |
| AB2 Risk | `ab2risk` | Chance-aware combat handling |
| AB2 RiskTie | `ab2risktie` | Combined risk and tie-breaking changes |
| AB2 Goals / Routes | `ab2goals` / `ab2route` | Target coverage / simulated travel |
| AB2 Endgame / Replies | `ab2endgame` / `ab2replies` | Endgame rules / wider first opponent reply |
| AB2 Controle | `ab2controle` | Cautious equal-value ordering and isolated-group candidate coverage |
| tournament-hybrid | `tournament-hybrid` | Selected AB2 Controle + V6 root-proposal hybrid |

## Settings and limits

- Internal width: seven complete candidate **turns**. The hybrid may add an eighth root option.
- Iterative deepening: ceiling of 24 plies; report completed mean depth separately. Transposition table: 50,000 entries.
- Normal local search budget: 1.5 s. Server allowance: 2 s, including communication and other overhead.
- Evaluation: population, human recruitment races, immediate threats and fragmentation.
- Chance search: weighted outcomes and bounds on remaining probability mass. The implementation differs from Ballard's full Star1/Star2 procedures.
- Server settings and rules must match the actual session. Local campaigns commonly use 200 plies and `server-v3.2.1`.
- Moves sent to the server remain adjacent. Multi-group turns do not permit jumping across cells.

Runtime dependencies include `agents/ab2_experiments.py`, `scripts/ab2/ab2_mcts_hybrid.py`, `scripts/mcts_v5/` and `scripts/mcts_v6/`.

See [results](../results/SUMMARY.md), [references](REFERENCES.md) and [validation](VALIDATION.md).
