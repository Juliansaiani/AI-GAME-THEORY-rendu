"""Evaluate the overnight neural candidate against V6 on fresh mixed maps."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

import campaign
import scripts.compare_v6_value_fast  # Register the fast network in spawn workers.
from campaign import atomic_json, run_campaign
from scripts.ab2.compare_v6_ab2_varied import V6, comparison_plan, make_maps, recorded_job, write_breakdown
from scripts.export_v6_examples import map_digest


def plan_for(model, checkpoint, *, workers=4, per_family=2, seed=20261225,
             map_seed=20261224, iterations=100000, move_time=2.0, margin=.5, max_plies=200):
    model = Path(model).resolve()
    raw = model.read_bytes()
    payload = json.loads(raw)
    known = set(payload["training_maps"]) | set(payload["validation_maps"])
    if any(map_digest(p.to_dict()) in known for _, p in make_maps(map_seed, per_family)):
        raise ValueError("An evaluation board exactly matches a training or validation board.")
    digest = sha256(raw).hexdigest()
    agent = (f"mcts-v6-value-fast:model={str(model)!r},model_sha256={digest!r},"
             f"weight=0.25,iterations={iterations}")
    plan = comparison_plan(checkpoint, agent=agent, opponent=f"mcts-v6:iterations={iterations}",
                           map_seed=map_seed, seed=seed, per_family=per_family, workers=workers,
                           move_time=move_time, margin=margin, max_plies=max_plies)
    paths = [Path(__file__), ROOT / "scripts/compare_v6_value_fast.py", ROOT / "scripts/compare_v6_value.py",
             ROOT / "scripts/benchmark_v6_value.py", ROOT / "scripts/train_v6_value.py"]
    plan["neural_source_sha256"] = {p.relative_to(ROOT).as_posix(): sha256(
        p.read_bytes().replace(b"\r\n", b"\n")).hexdigest() for p in paths}
    plan["model_sha256"] = digest
    return plan


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--per-family", type=int, default=2)
    parser.add_argument("--iterations", type=int, default=100000)
    parser.add_argument("--move-time", type=float, default=2.0)
    parser.add_argument("--margin", type=float, default=.5)
    parser.add_argument("--max-plies", type=int, default=200)
    parser.add_argument("--max-games", type=int)
    args = parser.parse_args(argv)
    try:
        plan = plan_for(args.model, args.checkpoint, workers=args.workers, per_family=args.per_family,
                        iterations=args.iterations, move_time=args.move_time, margin=args.margin,
                        max_plies=args.max_plies)
        if (args.checkpoint / "INVALID_RUN.json").exists():
            raise ValueError("This campaign has a recorded fault or timeout; inspect it first.")
        print(f"New model vs V6: {len(plan['jobs'])} games, {6 * args.per_family} mixed maps.", flush=True)
        print("Score 1 = new model wins; asymmetric boards are stress tests.", flush=True)

        def progress(done, total, result):
            if result is None:
                print(f"Saved {done}/{total}; waiting for games...", flush=True)
                return
            print(f"Saved {done}/{total}: {result['map_name']} candidate score {result['a_score']}", flush=True)
            invalid = [key for key in ("a_stats", "b_stats") if result[key]["timeouts"] or result[key]["faults"]]
            if invalid:
                atomic_json(args.checkpoint / "INVALID_RUN.json", dict(map=result["map_name"],
                            seed=result["seed"], sides=invalid))
                raise ValueError("Fault or timeout; saved game needs inspection.")

        original = campaign._run_job
        campaign._run_job = recorded_job
        try:
            report, interrupted = run_campaign(plan, args.checkpoint, max_games=args.max_games, progress=progress)
        finally:
            campaign._run_job = original
        write_breakdown(report, args.checkpoint)
        # The shared grouping function names its original matchup in the heading.
        breakdown = args.checkpoint / "breakdown.md"
        content = breakdown.read_text(encoding="utf-8").replace(
            "# V6 vs AB2 varied-map screening", "# New neural candidate vs V6", 1).replace(
            "scores are for V6.", "scores are for the neural candidate.", 1)
        breakdown.write_text(content, encoding="utf-8")
        print(f"{report['status'].upper()}: {report['completed_games']}/{report['total_games']} games", flush=True)
        print(f"Report: {args.checkpoint.resolve() / 'breakdown.md'}", flush=True)
        return 130 if interrupted else 0
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f"Evaluation failed: {error}\nCompleted checkpoints are preserved.\n")


if __name__ == "__main__":
    raise SystemExit(main())
