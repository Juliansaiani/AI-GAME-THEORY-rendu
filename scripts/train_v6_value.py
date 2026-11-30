"""Train a small, offline V6 outcome model; no game or tournament agent changes.

Inputs are replay-verified JSONL from export_v6_examples.py. Validation is by
exact initial map, stratified by recorded map-size family where available.
Exported JSON is an experimental artifact, not a playable tournament agent.
"""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
import math
from pathlib import Path
import sys

FEATURE_VERSION = "v6-relative-value-1"
CLASSES = (-1, 0, 1)


def distance(a, b):
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]))


def mean(values, default=0.0):
    return sum(values) / len(values) if values else default


def features(state, max_plies):
    """Map-size-independent, actor-relative aggregates, not a full board encoding."""
    if state.get("schema_version") != 1 or state.get("to_play") not in ("vampires", "werewolves"):
        raise ValueError("Unsupported state schema or actor.")
    if state.get("rules_profile") not in ("brief", "server-v3.2.1"):
        raise ValueError("Unknown game rules profile.")
    rows, cols = state["rows"], state["columns"]
    if not isinstance(max_plies, int) or max_plies < 1:
        raise ValueError("Every position needs a positive game turn cap.")
    mine = 3 if state["to_play"] == "vampires" else 4
    theirs = 4 if mine == 3 else 3
    own, enemy, villages = [], [], []
    for cell in state["cells"]:
        x, y, humans = cell[:3]
        if cell[mine]:
            own.append(((x, y), cell[mine]))
        if cell[theirs]:
            enemy.append(((x, y), cell[theirs]))
        if humans:
            villages.append(((x, y), humans))
    if not own or not enemy:
        raise ValueError("A decision position must contain both players.")
    diameter = max(1, rows - 1, cols - 1)
    remaining = max(0, max_plies - state["ply"])
    own_total, enemy_total = sum(n for _, n in own), sum(n for _, n in enemy)
    human_total = sum(n for _, n in villages)
    own_nearest = [min(distance(p, q) for q, _ in enemy) for p, _ in own]
    enemy_nearest = [min(distance(p, q) for q, _ in own) for p, _ in enemy]

    def side_stats(groups, nearest):
        counts = [n for _, n in groups]
        exposed = sum(n for (p, n), d in zip(groups, nearest)
                      if d == 1 and any(distance(p, q) == 1 and 2*m >= 3*n for q, m in (enemy if groups is own else own)))
        return [len(groups) / 32, sum(counts) / 255, max(counts) / 255,
                min(counts) / 255, mean(counts) / 255, exposed / 255,
                min(nearest) / 32, mean(nearest) / 32, mean(nearest) / diameter]

    own_reach, enemy_reach, races, own_recruit, enemy_recruit = [], [], [], [], []
    for target, humans in villages:
        d_own = min(distance(target, p) for p, _ in own)
        d_enemy = min(distance(target, p) for p, _ in enemy)
        own_reach.append(d_own)
        enemy_reach.append(d_enemy)
        races.append((d_enemy - d_own) / diameter)
        own_recruit.append(any(n >= humans and 2 * distance(target, p) - 1 <= remaining for p, n in own))
        enemy_recruit.append(any(n >= humans and 2 * distance(target, p) <= remaining for p, n in enemy))
    result = [rows / 32, cols / 32, rows * cols / 1024, state["ply"] / max_plies,
              remaining / max_plies, float(state["rules_profile"] == "server-v3.2.1"),
              len(villages) / 32, human_total / 255, max((n for _, n in villages), default=0) / 255,
              (own_total - enemy_total) / 255, own_total / max(1, own_total + enemy_total)]
    result.extend(side_stats(own, own_nearest))
    result.extend(side_stats(enemy, enemy_nearest))
    result.extend([min(own_reach, default=diameter) / 32, mean(own_reach, diameter) / 32,
                   min(enemy_reach, default=diameter) / 32, mean(enemy_reach, diameter) / 32,
                   mean(races), sum(r > 0 for r in races) / max(1, len(races)),
                   sum(r < 0 for r in races) / max(1, len(races)),
                   sum(own_recruit) / max(1, len(villages)), sum(enemy_recruit) / max(1, len(villages))])
    if not all(math.isfinite(v) for v in result):
        raise ValueError("Non-finite feature encountered.")
    return result


def family(name):
    for item in ("small", "medium", "large"):
        if f"-{item}-" in name:
            return item
    return "other"


def load_records(paths):
    records, by_map, game_info, seen = [], {}, {}, set()
    file_hashes = {}
    for path in paths:
        path = Path(path)
        file_hashes[str(path.resolve())] = sha256(path.read_bytes()).hexdigest()
        with path.open(encoding="utf-8") as stream:
            for number, line in enumerate(stream, 1):
                if not line.strip():
                    continue
                row = json.loads(line)
                if (row.get("schema_version") != 1 or row.get("teacher") != "mcts-v6"
                        or row.get("target_kind") != "sampled_game_outcome"
                        or row.get("policy_target_kind") != "chosen_move_only"
                        or row.get("search_fallback") is not False or row.get("value_target") not in CLASSES):
                    raise ValueError(f"Invalid or unsupported training record {path}:{number}.")
                game, board, ply = row["game_id"], row["map_id"], row["state"]["ply"]
                key = (game, ply)
                if key in seen:
                    raise ValueError(f"Duplicate game and turn at {path}:{number}.")
                seen.add(key)
                game_signature = (board, row["value_target"], row["opponent_spec"], row["state"]["to_play"])
                if game in game_info and game_info[game] != game_signature:
                    raise ValueError("A game has inconsistent map, outcome or opponent.")
                game_info[game] = game_signature
                map_family = family(row["map_name"])
                if board in by_map and by_map[board] != map_family:
                    raise ValueError("The same map has inconsistent family names.")
                by_map[board] = map_family
                records.append((board, game, features(row["state"], row["settings"]["max_plies"]),
                                CLASSES.index(row["value_target"])))
    if not records:
        raise ValueError("No usable records were found.")
    return records, by_map, file_hashes


def split_maps(by_map, seed, fraction):
    if len(by_map) < 2 or not 0 < fraction < 1:
        raise ValueError("Need at least two distinct maps and a validation fraction between 0 and 1.")
    families = defaultdict(list)
    for map_id, label in sorted(by_map.items()):
        families[label].append(map_id)
    selected = set()
    for label, maps in sorted(families.items()):
        ranked = sorted(maps, key=lambda x: sha256(f"{seed}:{label}:{x}".encode()).hexdigest())
        if len(ranked) >= 2:
            count = min(len(ranked) - 1, max(1, round(len(ranked) * fraction)))
            selected.update(ranked[:count])
    if not selected:
        selected.add(sorted(by_map, key=lambda x: sha256(f"{seed}:{x}".encode()).hexdigest())[0])
    return set(by_map) - selected, selected


def counts(rows):
    return {"positions": len(rows), "games": len({r[1] for r in rows}),
            "maps": len({r[0] for r in rows}),
            "positions_by_outcome": dict(Counter(str(CLASSES[r[3]]) for r in rows))}


def train(args):
    import torch
    import torch.nn.functional as F

    if args.output.exists():
        raise ValueError(f"Output already exists; refusing to overwrite: {args.output}")
    if args.device == "cuda" and not torch.cuda.is_available():
        raise ValueError("CUDA GPU is not available in this allocation; refusing a CPU fallback.")
    if args.epochs < 1 or args.batch_size < 1 or args.threads < 1 or args.patience < 1:
        raise ValueError("Epochs, batch size, threads and patience must be positive.")
    if not 0 < args.learning_rate <= 1:
        raise ValueError("Learning rate must be positive and at most 1.")
    torch.set_num_threads(args.threads)
    torch.manual_seed(args.seed)
    if args.device == "cuda":
        torch.cuda.manual_seed_all(args.seed)
    records, by_map, hashes = load_records(args.data)
    train_maps, val_maps = split_maps(by_map, args.seed, args.validation_fraction)
    train_rows = [r for r in records if r[0] in train_maps]
    val_rows = [r for r in records if r[0] in val_maps]
    if not train_rows or not val_rows:
        raise ValueError("Both map-separated training and validation must have examples.")
    n_features = len(train_rows[0][2])
    train_x = torch.tensor([r[2] for r in train_rows], dtype=torch.float32)
    means = train_x.mean(dim=0)
    scales = train_x.std(dim=0, unbiased=False).clamp(min=1e-4)
    device = torch.device(args.device)
    x_train = ((train_x - means) / scales).to(device)
    y_train = torch.tensor([r[3] for r in train_rows], dtype=torch.long, device=device)
    x_val = ((torch.tensor([r[2] for r in val_rows], dtype=torch.float32) - means) / scales).to(device)
    y_val = torch.tensor([r[3] for r in val_rows], dtype=torch.long, device=device)
    game_sizes = Counter(r[1] for r in train_rows)
    sample_weights = torch.tensor([1 / game_sizes[r[1]] for r in train_rows], dtype=torch.double)
    val_sizes = Counter(r[1] for r in val_rows)
    val_weights = torch.tensor([1 / val_sizes[r[1]] for r in val_rows], dtype=torch.float32, device=device)
    model = torch.nn.Sequential(torch.nn.Linear(n_features, 32), torch.nn.ReLU(),
                                torch.nn.Linear(32, 16), torch.nn.ReLU(), torch.nn.Linear(16, 3)).to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=args.learning_rate)
    sampler_rng = torch.Generator().manual_seed(args.seed)
    best_loss, best, best_epoch, stalled = float("inf"), None, 0, 0
    print("Device:", device, flush=True)
    if device.type == "cuda":
        print("GPU:", torch.cuda.get_device_name(0), flush=True)
    print("Training:", json.dumps(counts(train_rows)), flush=True)
    print("Validation:", json.dumps(counts(val_rows)), flush=True)
    print("Sampling games uniformly; split is by exact map, not by individual positions.", flush=True)
    for epoch in range(1, args.epochs + 1):
        model.train()
        indices = torch.multinomial(sample_weights, len(train_rows), replacement=True, generator=sampler_rng)
        for block in indices.split(args.batch_size):
            block = block.to(device)
            optimizer.zero_grad(set_to_none=True)
            loss = F.cross_entropy(model(x_train[block]), y_train[block])
            loss.backward()
            optimizer.step()
        model.eval()
        with torch.no_grad():
            logits = model(x_val)
            losses = F.cross_entropy(logits, y_val, reduction="none")
            val_loss = ((losses * val_weights).sum() / val_weights.sum()).item()
            accuracy = (((logits.argmax(dim=1) == y_val).float() * val_weights).sum() / val_weights.sum()).item()
        print(f"Epoch {epoch}: validation log-loss {val_loss:.4f}; game-weighted accuracy {accuracy:.3f}", flush=True)
        if val_loss < best_loss - 1e-5:
            best_loss, best_epoch, stalled = val_loss, epoch, 0
            best = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
        else:
            stalled += 1
            if stalled >= args.patience:
                break
    if best is None or not math.isfinite(best_loss):
        raise ValueError("Training produced no finite validation result.")
    # Baseline uses game-balanced outcome frequencies from the training split.
    baseline_counts = [0.0, 0.0, 0.0]
    for _, game, _, target in train_rows:
        baseline_counts[target] += 1 / game_sizes[game]
    total = sum(baseline_counts)
    baseline_probs = [max(1e-8, c / total) for c in baseline_counts]
    norm = sum(baseline_probs)
    baseline_probs = [p / norm for p in baseline_probs]
    baseline_loss = sum(-math.log(baseline_probs[r[3]]) / val_sizes[r[1]] for r in val_rows) / len(val_sizes)
    payload = {
        "schema_version": 1, "purpose": "experimental_offline_value_model_not_tournament_agent",
        "feature_version": FEATURE_VERSION, "feature_count": n_features,
        "classes": list(CLASSES), "architecture": [n_features, 32, 16, 3],
        "activation": "relu", "normalization": {"mean": means.tolist(), "scale": scales.tolist()},
        "parameters": {key: value.tolist() for key, value in best.items()},
        "train": counts(train_rows), "validation": counts(val_rows),
        "validation_log_loss": best_loss, "constant_baseline_log_loss": baseline_loss,
        "best_epoch": best_epoch, "seed": args.seed, "torch_version": torch.__version__,
        "training_device": args.device,
        "gpu_name": torch.cuda.get_device_name(0) if args.device == "cuda" else None,
        "training_parameters": {"epochs": args.epochs, "batch_size": args.batch_size,
                                "patience": args.patience, "threads": args.threads,
                                "learning_rate": args.learning_rate,
                                "validation_fraction": args.validation_fraction},
        "inputs_sha256": hashes,
        "trainer_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "training_maps": sorted(train_maps), "validation_maps": sorted(val_maps),
        "caveats": ["Outcome is one sampled game, not a calibrated optimal-play value.",
                    "Validation uses exact map identity; transformations must be grouped separately.",
                    "Not evaluated on untouched maps or real tournament hardware.",
                    "Opponent identity and historical repetitions are not model inputs."],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as stream:
        json.dump(payload, stream, allow_nan=False, indent=2)
        stream.write("\n")
    print(f"Best validation log-loss: {best_loss:.4f}; constant baseline: {baseline_loss:.4f}", flush=True)
    print(f"Experimental model saved: {args.output}", flush=True)
    print("No tournament agent was modified. Validation is not a match-strength result.", flush=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", nargs="+", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--device", choices=("cpu", "cuda"), default="cuda")
    parser.add_argument("--epochs", type=int, default=30)
    parser.add_argument("--batch-size", type=int, default=256)
    parser.add_argument("--patience", type=int, default=5)
    parser.add_argument("--threads", type=int, default=2)
    parser.add_argument("--learning-rate", type=float, default=0.001)
    parser.add_argument("--validation-fraction", type=float, default=0.2)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args(argv)
    try:
        train(args)
    except (OSError, ValueError, KeyError, TypeError, ImportError) as error:
        parser.exit(1, f"Training failed: {error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
