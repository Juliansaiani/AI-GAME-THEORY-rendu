"""Experimental V6 plus a learned value versus unmodified V6.

Uses CPU inference and fresh, role-balanced maps; completed games are resumable.
The network is trained offline and never updates itself during a match.
"""

import argparse
from hashlib import sha256
import json
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from agents import make_agent, register
from campaign import make_plan, run_campaign
from candidates import check_deadline
from mapgen import generate_maps
from scripts.benchmark_v6_value import ValueModel
from scripts.export_v6_examples import map_digest
from scripts.mcts_v6 import EndgameMCTSAgent
from simulator import get_outcome


@register("mcts-v6-value-experiment")
class ValueMCTSAgent(EndgameMCTSAgent):
    """Blend V6's leaf heuristic with a predicted actor-relative outcome."""

    def __init__(self, model, weight=0.25, model_sha256=None, **config):
        if (isinstance(weight, bool) or not isinstance(weight, (int, float))
                or not math.isfinite(weight) or not 0 <= weight <= 1):
            raise ValueError("weight must be a finite number between 0 and 1.")
        super().__init__(**config)
        raw = Path(model).read_bytes()
        if model_sha256 is not None and sha256(raw).hexdigest() != model_sha256:
            raise ValueError("Value model differs from the campaign model.")
        self.model = ValueModel(json.loads(raw))
        self.weight = weight
        self.value_evaluations = 0

    def leaf_value(self, position, species, *, deadline=None, max_plies=None):
        check_deadline(deadline)
        outcome = get_outcome(position, max_plies=max_plies)
        if outcome is not None:
            return outcome.value_for(species)
        baseline = super().leaf_value(position, species, deadline=deadline, max_plies=max_plies)
        # The network needs a known cap and was trained only for nonterminal states.
        if self.weight == 0 or max_plies is None:
            return baseline
        check_deadline(deadline)
        loss, _, win = self.model.predict(position.to_dict(), max_plies)
        check_deadline(deadline)
        learned = win - loss
        if position.to_play != species:
            learned = -learned
        self.value_evaluations += 1
        return (1 - self.weight) * baseline + self.weight * learned

    def choose_moves(self, position, context):
        self.value_evaluations = 0
        moves = super().choose_moves(position, context)
        self.info.update(version="v6-value-experiment", value_weight=self.weight,
                         value_evaluations=self.value_evaluations,
                         leaf_evaluation="v6-plus-learned-outcome")
        return moves


def comparison_plan(model_path, *, weight=0.25, map_seed=20261201, seed=20261202,
                    workers=4, rounds=1, iterations=100000,
                    move_time=2.0, margin=0.5, max_plies=200):
    model_path = Path(model_path).resolve()
    raw = model_path.read_bytes()
    payload = json.loads(raw)
    ValueModel(payload)  # Validate format and feature source before any jobs start.
    seen = set(payload["training_maps"]) | set(payload["validation_maps"])
    maps = []
    for family, count in (("small", 2), ("medium", 3), ("large", 3)):
        maps.extend(generate_maps(count, family=family, split="test", seed=map_seed))
    if any(map_digest(board.to_dict()) in seen for _, board in maps):
        raise ValueError("A test map matches a training or validation map; choose another map seed.")
    model_hash = sha256(raw).hexdigest()
    experimental = (f"mcts-v6-value-experiment:model={str(model_path)!r},"
                    f"model_sha256={model_hash!r},weight={weight!r},iterations={iterations}")
    control = f"mcts-v6:iterations={iterations}"
    make_agent(experimental)
    make_agent(control)
    plan = make_plan([experimental, control], maps, seed=seed, workers=workers,
                     rounds=rounds, max_plies=max_plies, move_time=move_time, margin=margin)
    paths = [Path(__file__), ROOT / "scripts/benchmark_v6_value.py",
             ROOT / "scripts/train_v6_value.py", ROOT / "scripts/export_v6_examples.py",
             *sorted((ROOT / "scripts/mcts_v5").glob("*.py")),
             *sorted((ROOT / "scripts/mcts_v6").glob("*.py"))]
    plan["experiment_source_sha256"] = {
        path.relative_to(ROOT).as_posix(): sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        for path in paths}
    plan["model_sha256"] = model_hash
    plan["map_identity_check"] = "no exact training or validation map; transformed relatives not checked"
    return plan


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True, type=Path)
    parser.add_argument("--checkpoint", required=True, type=Path)
    parser.add_argument("--weight", type=float, default=0.25)
    parser.add_argument("--map-seed", type=int, default=20261201)
    parser.add_argument("--seed", type=int, default=20261202)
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
        plan = comparison_plan(args.model, weight=args.weight, map_seed=args.map_seed,
                               seed=args.seed, workers=args.workers, rounds=args.rounds,
                               iterations=args.iterations, move_time=args.move_time,
                               margin=args.margin, max_plies=args.max_plies)
        print(f"V6 + value ({args.weight:g}) vs V6 | {len(plan['jobs'])} games | 8 maps | {args.workers} workers", flush=True)
        print(f"Thinking: {args.move_time - args.margin:g}s | hard allowance: {args.move_time:g}s", flush=True)
        print(f"Model SHA-256: {plan['model_sha256']}", flush=True)
        print("Fresh exact maps checked against training and validation; generated maps are symmetric.", flush=True)
        if args.dry_run:
            print("Plan validated; no games started.")
            return 0

        def progress(done, total, result):
            if result is None:
                print(f"Saved {done}/{total}; waiting for games...", flush=True)
            else:
                print(f"Saved {done}/{total}: {result['map_name']} | experimental score {result['a_score']}", flush=True)

        report, interrupted = run_campaign(plan, args.checkpoint, max_games=args.max_games, progress=progress)
        print(f"{report['status'].upper()}: {report['completed_games']}/{report['total_games']} games", flush=True)
        print(f"Report: {args.checkpoint.resolve() / 'report.md'}", flush=True)
        return 130 if interrupted else 0
    except (OSError, ValueError, KeyError, TypeError, OverflowError) as error:
        parser.exit(1, f"Comparison failed: {error}\nExisting checkpoints were preserved.\n")


if __name__ == "__main__":
    raise SystemExit(main())
