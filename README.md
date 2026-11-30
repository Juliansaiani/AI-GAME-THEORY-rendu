# Vampires vs Werewolves: our hybrid search agent
# A Structured guide for you Mr.Poli. 
**Julian Saiani, Abid Ahmed Reda, Adam Mounir, Kenzo Dubreuil**


Our tournament agent combines **Monte Carlo Tree Search (MCTS V6)** and **AB2 Controle**, an alpha-beta search. At each turn, MCTS proposes one move. AB2 considers it alongside its own candidates, searches possible replies and chooses the action sent to the server. Both searches share one deadline.

This page starts with the agent we selected, then follows the experiments that led us to it. Each stage links to its implementation and recorded comparison. The [complete results](results/SUMMARY.md) include additional per-map results, settings and diagnostics.

## Contents

1. [Our champion](#1-our-champion)
2. [Position representation and evaluation](#2-position-representation-and-evaluation)
3. [The foundations](#3-the-foundations)
4. [Alpha-beta: from AB0 to AB2 Controle](#4-alpha-beta-from-ab0-to-ab2-controle)
5. [MCTS: from V1 to V9](#5-mcts-from-v1-to-v9)
6. [Learning experiments](#6-learning-experiments)
7. [Hybrid selection and final comparisons](#7-hybrid-selection-and-final-comparisons)
8. [Running and validating the project](#8-running-and-validating-the-project)
9. [Files and evidence](#9-files-and-evidence)

## 1. Our champion

```text
Server update → current position → MCTS V6 → one proposed turn
                                                ↓
                             AB2 candidates + valid novel proposal
                                                ↓
                                alpha-beta search → chosen turn → server
```

We run MCTS **first**. It receives 15% of the remaining decision time, capped at 0.225 seconds. If it returns a supported move without falling back, AB2 generates its candidates and adds the proposal only when it is distinct. AB2 then searches the resulting root choices under the original deadline. If MCTS cannot provide a usable proposal, AB2 searches its own candidates.

The selected settings are width 7 at ordinary AB2 nodes, iterative deepening up to 24 plies, and a 50,000-entry transposition table. A ply is one player's turn. A novel MCTS proposal can add one root choice; MCTS does not run at every internal AB2 node. Our bot targets a 1.5-second search budget within the server's 2-second allowance.

- [Tournament entry point](tournament_bot.py) and [champion parameters](agents/tournament_hybrid.py)
- [Hybrid implementation](scripts/ab2/ab2_mcts_hybrid.py), [MCTS V6](scripts/mcts_v6/agent.py), and [AB2 Controle](agents/ab2_controle.py)
- [Hybrid tests](tests/ab2_mcts_hybrid_cases.py) and [client tests](tests/test_tournament_hybrid_client.py)
- [Detailed architecture](docs/ARCHITECTURE.md) and [local validation](docs/VALIDATION.md)

In our six-agent round robin, every pair played 96 games on 24 generated maps: **1,440 games** across 15 pairings. Against AB2 Controle, the hybrid recorded **31 wins, 46 draws and 19 losses**, a **56.25% match score** when a draw counts for half a point. It had the highest average score across the five opponents in this round robin. [Full matrix](experiments/supercomputer-centrale/reports/all-pairs-tournament/summary.md) / [Hybrid vs AB2 by map](experiments/supercomputer-centrale/reports/all-pairs-tournament/ab2-vs-hybrid/breakdown.md).

The comparison supports our choice on the tested maps. Games on the same map are correlated, and tournament maps may differ. We also tested the cost of giving time to MCTS in [Section 7](#7-hybrid-selection-and-final-comparisons).

## 2. Position representation and evaluation

The [game state](src/game.py) and [simulator position](src/simulator.py) store the dimensions, player to move, turn count, rules profile and occupied cells. Each cell records populations by species. The [client](src/client.py) handles server messages; the [simulator](src/simulator.py) applies candidate turns and checks outcomes. The [combat module](src/combat.py) implements battle probabilities and transitions.

The candidate generator creates a bounded set of complete turns, including selected movement, recruitment, attack, splitting and coordination options. AB2 scores and retains up to seven at ordinary nodes. [Candidate generation](src/candidates.py) / [candidate tests](tests/test_building_blocks.py).

For nonterminal positions, our [evaluation function](src/evaluation.py) combines population difference, the estimated race to human groups, immediate threats and a penalty for extra groups. It discounts distant human targets and accounts for the configured turn cap. The default weights are 1.0 for material, 0.8 for humans, 0.7 for threats and 0.1 for extra groups; the travel discount is 0.9 per turn. Actual wins and losses use terminal values.

## 3. The foundations

We began with a runnable client and a simple strategy, then added a CPU simulator to test ideas without a server. A shared agent interface, candidate generator and tournament runner let us compare search algorithms under consistent settings.

- [Baseline strategy](src/strategy.py) / [agent interface](agents/__init__.py) / [simulation](src/simulator.py)
- [Tournament runner](src/tournament.py) / [map generator](src/mapgen.py) / [checkpointed campaigns](src/campaign.py)
- [Simulator tests](tests/test_simulator.py) / [search tests](tests/test_search.py) / [tournament tests](tests/test_tournament.py)
- [Example and experiment maps](maps/INDEX.md)

Our results distinguish simulator campaigns, local server games and constructed position tests. We calculate match scores as **(wins + 0.5 × draws) / games**.

## 4. Alpha-beta: from AB0 to AB2 Controle

Our alpha-beta engine searches candidate turns and opponent replies. Alpha-beta pruning reduces work when a branch cannot improve the current result. Iterative deepening keeps the last completed search, and move ordering and a transposition table help search within the time budget. [Engine and AB0–AB8 profiles](agents/ab_variants.py) / [engine tests](tests/test_ab_variants.py).

| Profile | What we investigated | Code |
|---|---|---|
| AB0 | Fixed-depth alpha-beta baseline | [AB0 profile](agents/ab_variants.py) |
| AB1 | Iterative deepening and move ordering | [AB1 profile](agents/ab_variants.py) |
| AB2 | Transposition-table bounds and history ordering | [AB2 profile](agents/ab_variants.py) |
| AB3 | Strategic selection, coordinated turns and splits | [AB3 profile](agents/ab_variants.py) |
| AB4 | Principal variation search and aspiration windows | [AB4 profile](agents/ab_variants.py) |
| AB5 | Tactical quiescence extensions | [AB5 profile](agents/ab_variants.py) |
| AB6 | Stochastic combat outcomes and bounds | [AB6 profile](agents/ab_variants.py) / [combat](src/combat.py) |
| AB7 | Alternative heuristic weights | [tuning experiment](scripts/tune_ab7_weights.py) |
| AB8 | MTD(f) search with memory | [AB8 profile](agents/ab_variants.py) |

We investigated root ties, uncertain combats, target coverage, distant travel, first replies and endgames around the AB2 family. Implementations: [tie ordering](agents/ab2_tie.py), [combat risk](agents/ab2_risk.py), [goals](agents/ab2_goal_coverage.py), [routes](agents/ab2_routes.py), [reply coverage](agents/ab2_reply_coverage.py), and [endgame handling](agents/ab2_endgame.py). We also investigated [search width](scripts/ab2/overnight_ab2_width.py): width 10 was selected in one screen, but its holdout scored **0.469 vs AB2** and **0.531 vs V6**, while width 7 scored **0.573 vs V6**. [Width screen and holdout](experiments/supercomputer-centrale/reports/width-comparison/summary.md).

In an earlier local-server series, **AB2 vs AB3** recorded 3 wins and 1 draw in four games, while **AB6 vs AB3** recorded 3 wins and 1 loss in four games. Other screens explored search ceilings, distant objectives, tactical extensions and repetition penalties. These small tests guided subsequent variants; the settings, opponents and limitations are described in the [alpha-beta development results](results/SUMMARY.md#alpha-beta-development) and the underlying [server traces and experiment archive](results/archives/alpha-beta.zip).

**AB2 Controle** combines chance-aware combat, cautious ordering in relevant ties and additional coverage for an exposed isolated group. Against MCTS V6, its combined development and confirmation sample was **7 W / 4 D / 1 L in 12 games**, versus **4 / 3 / 5** for AB2 RiskTie. Eight RiskTie games were reused from a reference, so the combined table includes 16 new games and 8 reused games. [Code](agents/ab2_controle.py) / [tests](tests/test_ab2_controle.py) / [detailed results and individual games](results/SUMMARY.md#alpha-beta-development).

## 5. MCTS: from V1 to V9

MCTS explores a tree of candidate turns using adversarial UCT selection, simulated continuations, sampled combat outcomes and backpropagated values. V1 added position memory and turn-cap awareness. [Shared MCTS search](src/search.py) / [V1 memory](agents/mcts_memory.py) / [V1 tests](tests/test_mcts_memory.py).

We compared versions over 32-game local campaigns. Results are for the **first-named agent**. The older `ab2exp` width-7 reference is distinct from AB2 Controle. Some campaigns recorded timeouts or interruptions, as indicated in the linked reports.

| Agent and change | Comparison | W / D / L | Code and report |
|---|---|---:|---|
| V1: memory and clock | V1 vs older AB2 width 7 | 11 / 7 / 14 | [Code](agents/mcts_memory.py) / [report](docs/experiments/local-mcts-summaries/mcts-v1-vs-julian-ab2-width7/report.md) |
| V2: longer, coordinated rollouts | V2 vs V1 | 9 / 1 / 22 | [Code](agents/mcts_v2.py) / [report](docs/experiments/local-mcts-summaries/mcts-v2-vs-v1/report.md) |
| V3: coordination isolated | V3 vs V1 | 11 / 1 / 20 | [Code](agents/mcts_v3.py) / [report](docs/experiments/local-mcts-summaries/mcts-v3-vs-v1/report.md) |
| V4: adaptive search | V4 vs V1 | 14 / 1 / 17 | [Code](scripts/mcts_v4/agent.py) / [report](docs/experiments/local-mcts-summaries/mcts-v4-vs-v1/report.md) |
| V4: exploration-only control | Exploration-only vs V1 | 13 / 1 / 18 | [Code](scripts/mcts_v4/tuning.py) / [report](docs/experiments/local-mcts-summaries/mcts-v4-exploration-vs-v1/report.md) |
| V5: recruitment-feasibility value | V5 vs older AB2 width 7 | 13 / 11 / 8 | [Code](scripts/mcts_v5/value.py) / [report](docs/experiments/local-mcts-summaries/mcts-v5-vs-julian-ab2-width7/report.md); two games affected by standby/timeouts |
| V6: turn-cap-aware endgame | V6 vs V5 | 16 / 4 / 12 | [Code](scripts/mcts_v6/value.py) / [report](docs/experiments/local-mcts-summaries/mcts-v6-vs-v5-workers6/report.md) |
| V6: further comparison | V6 vs older AB2 width 7 | 16 / 10 / 6 | [Code](scripts/mcts_v6/agent.py) / [report](docs/experiments/local-mcts-summaries/mcts-v6-vs-ab2-workers6/report.md) |
| V7: persistent objectives | V7 vs V6 | 8 / 5 / 19 | [Code](scripts/mcts_v7/agent.py) / [report](docs/experiments/local-mcts-summaries/mcts-v7-vs-v6/report.md) |
| V8: interception guidance | V8 vs V6 | 11 / 2 / 19 | [Code](scripts/mcts_v8/agent.py) / [report](docs/experiments/local-mcts-summaries/mcts-v8-vs-v6/report.md) |
| V9: short recruitment planning | V9 vs V6 planned | No result in the recorded comparison table | [Code](scripts/mcts_v9/agent.py) / [runner](scripts/compare_mcts_v9.py) / [tests](tests/test_mcts_v9.py) |

V2, V3 and V7 had reported timeout issues in their local comparisons. We retained V6 as the MCTS reference. In a later 96-game varied-map campaign, **V6 vs AB2 Controle** recorded **40 W / 15 D / 41 L**, score **0.495**. [Per-map and symmetry breakdown](experiments/supercomputer-centrale/reports/v6-ab2-varied-20261220/breakdown.md).

## 6. Learning experiments

We used GPU resources for offline training and CPU resources for game generation and evaluation. The tournament hybrid does not load a neural network; its runtime uses the Python standard library.

We explored two small neural networks with different roles. **V6 + network** uses 38 board features to estimate loss, draw and win probabilities; in the experiment, its value is blended with V6's heuristic at rollout leaves. **Neural AB2** scores candidate turns from 20 position-and-action features, learning to imitate AB2's choices and promoting alternatives within AB2's root width. Both were trained offline and evaluated in matches; neither is part of the selected hybrid. [V6 value integration](scripts/compare_v6_value.py) / [AB2 policy integration](scripts/ab2/ab2_policy_agent.py).

| Experiment and opponent | Result | Code / evidence |
|---|---|---|
| V6 value pilot: predict game outcomes | Validation log-loss 0.7452 vs constant baseline 0.9828 | [Trainer](scripts/train_v6_value.py) / [weights](models/v6-value-2782928.json) |
| Later V6 value model vs V6 | 26 W / 0 D / 22 L, 48 games | [Model](models/v6-value-night-2784267.json) / [breakdown](experiments/supercomputer-centrale/reports/v6-night-eval-2784267/breakdown.md) |
| V6 vs AB2 Controle; V6 + value model vs AB2 Controle | 96 games each; scores 0.380 and 0.417 | [V6 report](experiments/supercomputer-centrale/reports/v6-nn-ab2-v6-20261230/breakdown.md) / [network report](experiments/supercomputer-centrale/reports/v6-nn-ab2-network-20261230/breakdown.md) |
| AB2 imitation model | Validation top-1 agreement 0.424 vs generator-first 0.505 | [Trainer](scripts/ab2/train_ab2_policy.py) / [weights](models/ab2-policy-2788914.json) |
| Neural AB2 vs AB2 Controle; neural AB2 vs V6 | 11 / 22 / 15 and 24 / 7 / 17, 48 games each | [Policy agent](scripts/ab2/ab2_policy_agent.py) / [vs AB2](experiments/supercomputer-centrale/reports/ab2-policy-2788914-vs-ab2/breakdown.md) / [vs V6](experiments/supercomputer-centrale/reports/ab2-policy-2788914-vs-v6/breakdown.md) |

The value labels are sampled game outcomes; imitation labels are AB2's selected actions. Validation agreement or loss measures the training task, while match campaigns measure play under their own conditions. [Datasets](data/) / [model files](models/) / [training details](results/SUMMARY.md#offline-learning).

## 7. Hybrid selection and final comparisons

We tested several ways to improve AB2. These screens use the candidate as the first-named player:

| Candidate vs opponent | Games | Result | Implementation and report |
|---|---:|---|---|
| Sampled-root AB2 vs AB2 Controle | 96 | 22 W / 51 D / 23 L | [Code](scripts/ab2/ab2_root_sampling.py) / [report](experiments/supercomputer-centrale/reports/ab2-root-sampling-ab2-20270107/breakdown.md) |
| Root-diverse AB2 vs AB2 Controle | 96 | Score 0.479 | [Code](scripts/ab2/ab2_root_diversity.py) / [report](experiments/supercomputer-centrale/reports/ab2-root-diverse-ab2-20270107/breakdown.md) |
| Quiescence vs AB2 Controle | 24 | 4 / 15 / 5 | [Screen](scripts/ab2/screen_ab2_tactics.py) / [report](experiments/supercomputer-centrale/reports/ab2-tactical-screen-quiescence-20270201/breakdown.md) |
| Previous-move ordering vs AB2 Controle | 24 | 5 / 13 / 6 | [Code](scripts/ab2/ab2_previous_move.py) / [report](experiments/supercomputer-centrale/reports/ab2-tactical-screen-ordering-20270201/breakdown.md) |
| Repetition escape vs AB2 Controle | 24 | 9 / 6 / 9 | [Code](scripts/ab2/ab2_deadlock_escape.py) / [report](experiments/supercomputer-centrale/reports/ab2-deadlock-screen-escape-ab2-20270211/breakdown.md) |
| Repetition escape vs V6 | 24 | 14 / 0 / 10; AB2 control had the same aggregate | [Code](scripts/ab2/ab2_deadlock_escape.py) / [candidate report](experiments/supercomputer-centrale/reports/ab2-deadlock-screen-escape-v6-20270211/breakdown.md) / [control report](experiments/supercomputer-centrale/reports/ab2-deadlock-screen-control-v6-20270211/breakdown.md) |

### Selecting and checking the hybrid

We implemented MCTS as a root proposal for AB2 Controle and compared it with AB2 and MCTS V6. In the six-agent round robin, the hybrid scored **0.5625 vs AB2**, **0.667 vs V6**, **0.667 vs V6 + value network**, **0.505 vs neural AB2**, and **0.703 vs V1**. Each pairing had 96 games. [Hybrid code](scripts/ab2/ab2_mcts_hybrid.py) / [runner](scripts/overnight_round_robin.py) / [full results](experiments/supercomputer-centrale/reports/all-pairs-tournament/summary.md).

Pairing details: [AB2 vs hybrid](experiments/supercomputer-centrale/reports/all-pairs-tournament/ab2-vs-hybrid/breakdown.md), [V6 vs hybrid](experiments/supercomputer-centrale/reports/all-pairs-tournament/v6-vs-hybrid/breakdown.md), [V6 + value network vs hybrid](experiments/supercomputer-centrale/reports/all-pairs-tournament/v6-nn-vs-hybrid/breakdown.md), [neural AB2 vs hybrid](experiments/supercomputer-centrale/reports/all-pairs-tournament/ab2-nn-vs-hybrid/breakdown.md), and [hybrid vs V1](experiments/supercomputer-centrale/reports/all-pairs-tournament/hybrid-vs-v1/breakdown.md). Each report states whose score is shown.

We asked whether allocating time to MCTS helped relative to an AB2 control that waited for the same nominal time. In 48 games per condition against V6, the hybrid scored **0.646**, the wait-only AB2 **0.677**, and full-time AB2 **0.594**. Against AB2, the hybrid scored **0.521** and the wait-only control **0.479**. The waiting control approximates wall-time cost, and these samples do not isolate a consistent MCTS benefit. [Time-control code](scripts/ab2/ab2_mcts_time_control.py) / [comparison](experiments/supercomputer-centrale/reports/hybrid-time-control/summary.md).

Finally, we tested a detector for guaranteed one-turn wins. The upgraded hybrid scored **7 / 9 / 8 vs the hybrid** and **9 / 9 / 6 vs AB2**, 24 games each. The unchanged hybrid also scored **9 / 9 / 6 vs AB2** in the matched control. The detector did not trigger in the two upgrade screens, so we kept the previously tested hybrid. [Detector](scripts/ab2/ab2_forced_win.py) / [upgraded agent](agents/hybrid_root_win.py) / [vs hybrid](experiments/supercomputer-centrale/reports/final-hybrid-root-win-upgrade-hybrid-20271129/breakdown.md) / [vs AB2](experiments/supercomputer-centrale/reports/final-hybrid-root-win-upgrade-ab2-20271129/breakdown.md) / [hybrid control](experiments/supercomputer-centrale/reports/final-hybrid-root-win-hybrid-ab2-20271129/breakdown.md).

## 8. Running and validating the project

The champion requires Python 3.10+ and the standard library. The server supplies the address and port:

```bash
python tournament_bot.py SERVER_IP SERVER_PORT
```

We played the tournament under the name **MCTSV6 X AB2**. To send that same name to the server, run:

```bash
python tournament_bot.py --name "MCTSV6 X AB2" SERVER_IP SERVER_PORT
```

If the tournament launcher adds the IP address and port automatically, give it the command through `--name "MCTSV6 X AB2"`; it will append those two arguments. Without `--name`, the bot identifies itself as `AI-GAME-THEORY`.

Run the test suite:

```bash
python -B -m unittest discover -s tests -t . -v
```

The [validation guide](docs/VALIDATION.md) documents the bot ZIP, mock protocol tests and local server checks. The actual tournament machine, server configuration and network should be checked in the competition environment. [Client tests](tests/test_tournament_hybrid_client.py) / [server smoke-test script](scripts/smoke_tournament_server.py) / [source bundle](deliverables/bot.zip).

For a six-agent preflight without starting games (Python 3.12+ for fast neural inference):

```bash
python -B scripts/overnight_round_robin.py --base .local/round-robin --value-model models/v6-value-night-2784267.json --policy-model models/ab2-policy-2788914.json --preflight
```

Training scripts use PyTorch offline; the selected bot does not. SLURM scripts require an appropriate cluster environment. [Experiment commands and input details](results/SUMMARY.md#running-comparisons).

## 9. Files and evidence

| Location | Contents |
|---|---|
| [src/](src/) / [agents/](agents/) | Board representation, simulator, client and search agents |
| [scripts/](scripts/) / [AB2 scripts](scripts/ab2/) / [tests/](tests/) | Comparisons, training, cluster runners and tests |
| [maps/](maps/) / [models/](models/) / [data/](data/) | Experiment boards, trained models and datasets |
| [Results summary](results/SUMMARY.md) / [comparison data](results/comparison-data.json) | Detailed results and source references |
| [Alpha-beta archive](results/archives/alpha-beta.zip) | Server traces, test positions, maps and experiment records |
| [MCTS archive](results/archives/mcts.zip) | MCTS reports and diagnostic records |
| [Cluster archive](results/archives/supercomputer-centrale.zip) | Campaign checkpoints, logs, models and datasets |
| [References](docs/REFERENCES.md) / [bibliography](docs/references.bib) | Research sources and course material |

The [archive index](results/INDEX.json) links each report to its recorded source. Our comparisons cover the tested maps and opponents; several games share each map layout.
