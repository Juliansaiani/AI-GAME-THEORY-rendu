# Experiment results

W/D/L refers to the named candidate. Match score = (wins + 0.5 × draws) / games. Simulator runs, server games and position tests are different forms of evidence.

## Alpha-beta development

| Test | Observation | Decision |
|---|---|---|
| AB2 and AB6 vs AB3, real server | AB2: 3/1/0; AB6: 3/0/1, four games each | AB2 as an efficient base; retain chance handling as a research direction |
| Higher search ceiling, same 1.5 s budget | Higher vs original ceiling: 2/2/0 in four simulated games | Keep iterative deepening; report completed mean depth, not the ceiling |
| Distant maps: target guidance and simulated travel | Faster contact in some cases; results depended on starting role | No robust gain established |
| Widths 6, 8 and 7 | Five variants tied at 8/16/8 each in an 80-game campaign. Width 7 later beat guidance 6/8/2 in 16 games | Width 7 is a candidate, not a proven improvement over width 6 |
| Tactical extensions | No clear gain | Not enabled in the final preset |
| Repetition penalty | 0/2/2 against the reference | Do not retain this penalty setting |
| Root tie-breaking | Equal-valued moves and cached root choices explained some loops; revised ordering resolved two targeted cases in 33 and 37 plies | Keep as a targeted correction; general gain unconfirmed |
| AB2 Controle | Cautious equal-value ordering and extra directions for an isolated small group | Improved the small comparison below; effects were not fully separated |

### AB2 Controle against MCTS V6

Width 7, 50,000-entry table, 1.5 s search target, 2 s simulator allowance and 200-ply cap. Depth is the mean completed iterative-deepening depth.

| Candidate / set | Games | W / D / L | Mean time | Max time | Mean depth |
|---|---:|---:|---:|---:|---:|
| RiskTie / reused development reference | 8 | 4 / 1 / 3 | 1.496 s | 1.504 s | 9.21 |
| Controle / development | 8 | 5 / 2 / 1 | 1.464 s | 1.507 s | 10.98 |
| RiskTie / confirmation | 4 | 0 / 2 / 2 | 1.472 s | 1.502 s | 7.08 |
| Controle / confirmation | 4 | 2 / 2 / 0 | 1.442 s | 1.513 s | 9.12 |
| RiskTie / combined | 12 | 4 / 3 / 5 | 1.484 s | 1.504 s | 8.15 |
| Controle / combined | 12 | 7 / 4 / 1 | 1.451 s | 1.513 s | 9.93 |

We played sixteen new games and reused eight reference games across three maps. The new runs recorded no faults, simulator timeouts or internal fallbacks in the trace check. One isolated group still died after the correction. These simulations do not validate the university PC or official server.

<details>
<summary>Sixteen new games: results and timing</summary>

V = vampires; W = werewolves. Populations are V / W. Result and times refer to the alpha-beta candidate.

| # | Map | Candidate | Side / first | Result | Final V / W | Plies | Mean / max time |
|---|---|---|---|---|---:|---:|---:|
| 1 | thetrap | Controle | V / V | Win | 7 / 0 | 195 | 1.477 / 1.507 s |
| 2 | thetrap | Controle | W / V | Draw | 0 / 0 | 2 | 1.500 / 1.500 s |
| 3 | thetrap | Controle | V / W | Win | 1 / 0 | 2 | 1.500 / 1.500 s |
| 4 | thetrap | Controle | W / W | Win | 0 / 6 | 51 | 1.500 / 1.501 s |
| 5 | comparison | Controle | V / V | Loss | 0 / 23 | 39 | 1.500 / 1.500 s |
| 6 | comparison | Controle | W / V | Win | 0 / 22 | 64 | 1.500 / 1.500 s |
| 7 | comparison | Controle | V / W | Draw | 52 / 52 | 200 | 1.410 / 1.507 s |
| 8 | comparison | Controle | W / W | Win | 0 / 20 | 63 | 1.500 / 1.500 s |
| 9 | confirmation | RiskTie | V / V | Loss | 0 / 4 | 27 | 1.500 / 1.500 s |
| 10 | confirmation | Controle | V / V | Win | 42 / 8 | 200 | 1.438 / 1.502 s |
| 11 | confirmation | RiskTie | W / V | Draw | 26 / 26 | 200 | 1.461 / 1.500 s |
| 12 | confirmation | Controle | W / V | Draw | 26 / 26 | 200 | 1.461 / 1.504 s |
| 13 | confirmation | RiskTie | V / W | Draw | 26 / 26 | 200 | 1.462 / 1.502 s |
| 14 | confirmation | Controle | V / W | Win | 58 / 9 | 200 | 1.460 / 1.500 s |
| 15 | confirmation | RiskTie | W / W | Loss | 18 / 0 | 115 | 1.500 / 1.502 s |
| 16 | confirmation | Controle | W / W | Draw | 36 / 36 | 200 | 1.408 / 1.513 s |

</details>

## MCTS development

Each local comparison has 32 games. The older `ab2exp` is not AB2 Controle.

| Comparison | W / D / L | Outcome / limitation |
|---|---:|---|
| V1 vs older AB2 width 7 | 11 / 7 / 14 | Starting reference |
| V2 vs V1 | 9 / 1 / 22 | Combined rollout changes; timeouts reported |
| V3 vs V1 | 11 / 1 / 20 | Coordination change; timeouts reported |
| V4 vs V1 | 14 / 1 / 17 | More losses than wins |
| V4 exploration only vs V1 | 13 / 1 / 18 | More losses than wins |
| V5 vs older AB2 width 7 | 13 / 11 / 8 | Recruitment feasibility; two games affected by standby/timeouts |
| V6 vs V5 | 16 / 4 / 12 | Endgame-aware V6 retained as the reference |
| V6 vs older AB2 width 7 | 16 / 10 / 6 | Favourable against this older profile |
| V7 vs V6 | 8 / 5 / 19 | Persistent objectives; no gain, timeouts reported |
| V8 vs V6 | 11 / 2 / 19 | Interception preference; more losses than wins |

### Diagnostics

- Recruitment stalls: compare legal candidates, recruitment feasibility and leaf values in saved positions.
- Oscillation: inspect repeated full boards and equal-valued moves; root memory can affect tie-breaking.
- Combat losses: inspect sampled outcomes, equal-value risk ordering and missing opponent replies.
- Isolated groups: reserve alternative movement candidates; this does not guarantee survival.
- Moves remain adjacent. Coordinated turns and simulated travel do not allow legal multi-cell jumps.

## Offline learning

We used PyTorch only for offline training experiments run by Reda on the Supercomputer Centrale. Our delivered bot does not use PyTorch or load a neural network.

| Experiment | Measurement | Selection |
|---|---|---|
| Value pilot | Validation loss 0.7452 vs constant baseline 0.9828 | Prediction quality, not match strength |
| Later value model | 26/0/22 vs V6, 48 games | No reliable gain established; different data split from the pilot |
| V6 and V6 + network vs AB2 | Match scores 0.380 and 0.417; 96 games each | Map-dependent results; no replacement justified |
| AB2 imitation | Validation agreement 0.424 vs generator-first baseline 0.505 | Did not beat the imitation baseline |
| AB2 + network | 11/22/15 vs AB2; 24/7/17 vs V6, 48 games each | Network not retained |

Exact-map splits do not exclude related boards. The [models](../models/), [datasets](../data/) and cluster archive provide the inputs and records.

## Final hybrid selection

MCTS V6 proposes one root move; AB2 Controle keeps its candidates and searches a novel proposal under the shared deadline. MCTS receives at most 0.225 s. We used MCTS/minimax research as inspiration for this root-proposal design.

### Six-agent round robin

15 pairs × 96 games = 1,440 simulated games. Each pair uses 24 generated maps and four side/starting-role combinations. Cells show the row agent's match score.

| Agent | AB2 | V6 | V6 + network | AB2 + network | Hybrid | V1 |
|---|---:|---:|---:|---:|---:|---:|
| AB2 | — | 0.651 | 0.708 | 0.495 | 0.438 | 0.682 |
| V6 | 0.349 | — | 0.458 | 0.370 | 0.333 | 0.474 |
| V6 + network | 0.292 | 0.542 | — | 0.297 | 0.333 | 0.474 |
| AB2 + network | 0.505 | 0.630 | 0.703 | — | 0.495 | 0.745 |
| Hybrid | 0.562 | 0.667 | 0.667 | 0.505 | — | 0.703 |
| V1 | 0.318 | 0.526 | 0.526 | 0.255 | 0.297 | — |

Hybrid vs AB2: **31 W / 46 D / 19 L**, score **56.25%**, maximum hybrid decision time **1.55 s**, no recorded faults/timeouts in that pair. We selected the hybrid from these internal comparisons.

### Time-cost control

The waiting control approximates elapsed time; MCTS has a different CPU workload. Each row has 48 games.

| Candidate | Opponent | W / D / L | Score | Mean completed depth |
|---|---|---:|---:|---:|
| Hybrid | V6 | 26 / 10 / 12 | 0.646 | 9.95 |
| AB2 with wait | V6 | 28 / 9 / 11 | 0.677 | 10.05 |
| Full-time AB2 | V6 | 23 / 11 / 14 | 0.594 | 10.81 |
| Hybrid | AB2 | 14 / 22 / 12 | 0.521 | 12.33 |
| AB2 with wait | AB2 | 10 / 26 / 12 | 0.479 | 12.68 |

The effect varied by opponent: the hybrid scored below the waiting control against V6 and above it against AB2.

### Other screens

| Candidate / opponent | Games | Candidate result | Decision |
|---|---:|---|---|
| Root sampling / AB2 | 96 | 22 / 51 / 23 | Not selected |
| Root diversity / AB2 | 96 | Score 0.479 | Not selected |
| Quiescence / AB2 | 24 | 4 / 15 / 5 | Not selected |
| Previous-move ordering / AB2 | 24 | 5 / 13 / 6 | Not selected |
| Repetition escape / AB2 | 24 | 9 / 6 / 9 | Behaviour changed; score unchanged |
| Repetition escape / V6 | 24 | 14 / 0 / 10 | Matched AB2 control had the same total |
| Immediate-win detector / hybrid | 24 | 7 / 9 / 8 | Not selected |
| Immediate-win detector / AB2 | 24 | 9 / 9 / 6 | Same total as the hybrid control |

The win detector passed a constructed tactical case but had zero activations across its two screens; it was not added to the delivered bot.

## Running comparisons

- `scripts/overnight_round_robin.py` prepares all six agents. It requires both `--value-model` and `--policy-model`, even when the selected pair is hybrid vs AB2. Ready-to-use weights are in [`models/`](../models/); input datasets are in [`data/`](../data/). No archive extraction is needed.
- For a hybrid vs AB2 comparison without neural models, use `scripts/ab2/screen_ab2_mcts_hybrid.py` with `--condition hybrid-ab2` and a `--checkpoint` directory.
- These are experiment-runner requirements. The delivered `tournament_bot.py` needs no neural model files.

Validate the six-agent setup without starting games (Python 3.12+ for fast neural inference):

```powershell
python -B scripts/overnight_round_robin.py --base .local/round-robin --value-model models/v6-value-night-2784267.json --policy-model models/ab2-policy-2788914.json --preflight
```

PyTorch is needed only to train experimental models offline. Comparisons load the JSON weights without PyTorch, and our delivered bot does not use it. Existing-input paths in the cluster scripts use `models/` and `data/`; newly generated datasets and weights still go to `.local/`. Cluster scripts require the matching Slurm environment. [INDEX.json](INDEX.json) records the original archive members and hashes of the supplied inputs.

## Evidence

| File | Contents |
|---|---|
| [comparison-data.json](comparison-data.json) | Measured summaries, 16 new game records and source locations/hashes |
| [Alpha-beta archive](archives/alpha-beta.zip) | Per-turn traces, replay positions, maps, server games and tuning protocols |
| [MCTS archive](archives/mcts.zip) | JSON logs, per-map reports and version diagnostics |
| [Supercomputer Centrale archive](archives/supercomputer-centrale.zip) | Campaign checkpoints, training data, weights, manifests and compute logs |
| [INDEX.json](INDEX.json) | Archive hashes and map provenance |

The comparison reports are available directly in the repository. Their source locations and checksums are recorded in `comparison-data.json`.

## Interpretation limits

- Results describe the tested maps and opponents. Four roles on one map share its layout.
- Exact board comparisons are needed to check overlap between map sets. The seed-offset formula can repeat an internal seed for some parameter choices; related boards can also have different identities.
- We used asymmetric boards as stress tests and screening results for model selection. Performance on new tournament maps remains to be measured.

`INDEX.json` hashes refer to the committed file bytes. Browsing maps and `comparison-data.json` use LF line endings. Original archive hashes are retained separately.

See [implementation](../docs/ARCHITECTURE.md), [references](../docs/REFERENCES.md) and [validation](../docs/VALIDATION.md).
