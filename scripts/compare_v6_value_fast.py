"""Test a faster CPU evaluation of the existing V6 value model.

The model, features and 25% blend are unchanged. math.sumprod performs the
neural dot products in native code; tiny floating-point differences are normal.
"""

import argparse
from hashlib import sha256
import json
import math
from pathlib import Path
import statistics
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from agents import make_agent, register
from campaign import make_plan, run_campaign
from mapgen import generate_maps
from scripts.benchmark_v6_value import ValueModel, reservoir
from scripts.compare_v6_value import ValueMCTSAgent
from scripts.export_v6_examples import map_digest
from scripts.train_v6_value import features
from simulator import Position


class FastValueModel(ValueModel):
    """Use native dot products while retaining the original feature function."""

    def __init__(self, payload):
        if not hasattr(math, "sumprod"):
            raise ValueError("Fast inference needs Python 3.12 or newer (math.sumprod).")
        super().__init__(payload)

    def predict(self, state, max_plies):
        vector = features(state, max_plies)
        if len(vector) != self.shape[0]:
            raise ValueError("Feature dimension differs from the model.")
        vector = [(x - mean) / scale for x, mean, scale in zip(vector, self.mean, self.scale)]
        for index, (weights, biases) in enumerate(self.layers):
            vector = [bias + math.sumprod(row, vector) for row, bias in zip(weights, biases)]
            if index < len(self.layers) - 1:
                vector = [max(0.0, value) for value in vector]
        if not all(math.isfinite(value) for value in vector):
            raise ValueError("The model returned non-finite scores.")
        highest = max(vector)
        exponentials = [math.exp(value - highest) for value in vector]
        total = sum(exponentials)
        return [x / total for x in exponentials]


@register("mcts-v6-value-fast")
class FastValueMCTSAgent(ValueMCTSAgent):
    def __init__(self, model, **config):
        super().__init__(model, **config)
        raw = Path(model).read_bytes()
        if config.get("model_sha256") is not None and sha256(raw).hexdigest() != config["model_sha256"]:
            raise ValueError("Value model differs from the campaign model.")
        self.model = FastValueModel(json.loads(raw))

    def choose_moves(self, position, context):
        moves = super().choose_moves(position, context)
        self.info["version"] = "v6-value-fast"
        return moves


def compare_inference(model_path, datasets, samples_per_family=64):
    payload = json.loads(Path(model_path).read_text(encoding="utf-8"))
    original, fast = ValueModel(payload), FastValueModel(payload)
    samples, available = reservoir(datasets, samples_per_family, 42)
    rows = []
    for family, positions in sorted(samples.items()):
        for state, cap in positions:
            # Include the same Position -> dict conversion used by both agents.
            rows.append((family, Position.from_dict(state), cap))
    durations = {name: {"original": [], "fast": []} for name in samples}
    max_error = 0.0
    for index, (family, position, cap) in enumerate(rows):
        predictions = {}
        # Alternate order to reduce systematic warm-up/order effects.
        order = (("original", original), ("fast", fast))
        if index % 2:
            order = tuple(reversed(order))
        for name, model in order:
            start = time.perf_counter_ns()
            predictions[name] = model.predict(position.to_dict(), cap)
            durations[family][name].append((time.perf_counter_ns() - start) / 1e6)
        max_error = max(max_error, *(abs(a-b) for a, b in zip(predictions["original"], predictions["fast"])))
    if max_error > 1e-10:
        raise ValueError(f"Optimized predictions differ too much: {max_error:g}")
    print(f"Available data positions: {json.dumps(available, sort_keys=True)}")
    print(f"Maximum prediction difference across {len(rows)} positions: {max_error:.3g}")
    for family, groups in sorted(durations.items()):
        old, new = statistics.median(groups["original"]), statistics.median(groups["fast"])
        print(f"{family}: {len(groups['fast'])} positions | median original {old:.3f} ms"
              f" | fast {new:.3f} ms | ratio {new/old:.3f}")
    print("Timings include Position serialization, features and inference; not complete decision timing.")


def comparison_plan(model_path, *, opponent="v6", weight=0.25, map_seed=20261210,
                    seed=20261211, workers=4, rounds=1, iterations=100000,
                    move_time=2.0, margin=0.5, max_plies=200):
    if opponent not in ("v6", "network"):
        raise ValueError("Opponent must be v6 or network.")
    model_path = Path(model_path).resolve()
    raw = model_path.read_bytes()
    payload = json.loads(raw)
    FastValueModel(payload)
    known = set(payload["training_maps"]) | set(payload["validation_maps"])
    maps = []
    for family, count in (("small", 2), ("medium", 3), ("large", 3)):
        maps.extend(generate_maps(count, family=family, split="test", seed=map_seed))
    if any(map_digest(board.to_dict()) in known for _, board in maps):
        raise ValueError("Test map matches a training or validation map.")
    model_hash = sha256(raw).hexdigest()
    params = (f"model={str(model_path)!r},model_sha256={model_hash!r},"
              f"weight={weight!r},iterations={iterations}")
    challenger = f"mcts-v6-value-fast:{params}"
    other = f"mcts-v6-value-experiment:{params}" if opponent == "network" else f"mcts-v6:iterations={iterations}"
    make_agent(challenger)
    make_agent(other)
    plan = make_plan([challenger, other], maps, seed=seed, workers=workers,
                     rounds=rounds, max_plies=max_plies, move_time=move_time, margin=margin)
    paths = [Path(__file__), ROOT / "scripts/compare_v6_value.py",
             ROOT / "scripts/benchmark_v6_value.py", ROOT / "scripts/train_v6_value.py",
             ROOT / "scripts/export_v6_examples.py", *sorted((ROOT / "scripts/mcts_v5").glob("*.py")),
             *sorted((ROOT / "scripts/mcts_v6").glob("*.py"))]
    plan["experiment_source_sha256"] = {
        p.relative_to(ROOT).as_posix(): sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        for p in paths}
    plan["model_sha256"] = model_hash
    plan["map_identity_check"] = "no exact training or validation map; transformed relatives not checked"
    return plan


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True, type=Path)
    parser.add_argument("--benchmark-data", nargs="+", type=Path)
    parser.add_argument("--samples-per-family", type=int, default=64)
    parser.add_argument("--opponent", choices=("v6", "network"), default="v6")
    parser.add_argument("--checkpoint", type=Path)
    parser.add_argument("--weight", type=float, default=0.25)
    parser.add_argument("--map-seed", type=int, default=20261210)
    parser.add_argument("--seed", type=int, default=20261211)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--rounds", type=int, default=1)
    parser.add_argument("--iterations", type=int, default=100000)
    parser.add_argument("--move-time", type=float, default=2.0)
    parser.add_argument("--margin", type=float, default=0.5)
    parser.add_argument("--max-plies", type=int, default=200)
    parser.add_argument("--max-games", type=int)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.benchmark_data:
            if args.samples_per_family < 1:
                raise ValueError("samples-per-family must be positive.")
            compare_inference(args.model, args.benchmark_data, args.samples_per_family)
            return 0
        if not args.checkpoint:
            raise ValueError("Provide --checkpoint for a comparison campaign.")
        plan = comparison_plan(args.model, opponent=args.opponent, weight=args.weight,
                               map_seed=args.map_seed, seed=args.seed, workers=args.workers,
                               rounds=args.rounds, iterations=args.iterations, move_time=args.move_time,
                               margin=args.margin, max_plies=args.max_plies)
        print(f"Fast V6 + value vs {args.opponent}: {len(plan['jobs'])} games on 8 maps", flush=True)
        print(f"Search deadline {args.move_time - args.margin:g}s; allowance {args.move_time:g}s", flush=True)
        print(f"Model SHA-256: {plan['model_sha256']}", flush=True)
        if args.dry_run:
            print("Plan validated; no games started.")
            return 0

        def progress(done, total, result):
            if result is None:
                print(f"Saved {done}/{total}; waiting for games...", flush=True)
            else:
                print(f"Saved {done}/{total}: {result['map_name']} | fast score {result['a_score']}", flush=True)

        report, interrupted = run_campaign(plan, args.checkpoint, max_games=args.max_games, progress=progress)
        print(f"{report['status'].upper()}: {report['completed_games']}/{report['total_games']} games", flush=True)
        print(f"Report: {args.checkpoint.resolve() / 'report.md'}", flush=True)
        return 130 if interrupted else 0
    except (OSError, ValueError, KeyError, TypeError, OverflowError) as error:
        parser.exit(1, f"Experiment failed: {error}\nExisting checkpoints were preserved.\n")


if __name__ == "__main__":
    raise SystemExit(main())
