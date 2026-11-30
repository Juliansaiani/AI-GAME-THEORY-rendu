"""Compare sampled-root AB2 with unchanged AB2 or V6 on fresh mixed maps."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

import campaign
import scripts.ab2.ab2_root_sampling  # Register for spawned workers.
from campaign import atomic_json, read_games, run_campaign
from mapgen import generate_maps
from scripts.ab2.compare_v6_ab2_varied import AB2, V6, comparison_plan, make_maps, recorded_job, write_breakdown
from scripts.export_v6_examples import map_digest


def plan_for(checkpoint, *, opponent="ab2", samples=8, model=None, per_family=4, workers=6,
             map_seed=20270107, seed=20270108, max_plies=200, move_time=2.0, margin=.5):
    if opponent not in ("ab2", "v6"):
        raise ValueError("opponent must be ab2 or v6")
    if type(samples) is not int or not 0 <= samples <= 64:
        raise ValueError("samples must be an integer from 0 through 64")
    maps = {map_digest(p.to_dict()) for _, p in make_maps(map_seed, per_family)}
    known = set()
    for old_seed, count in ((20261220, 4), (20261222, 2), (20261224, 2), (20261230, 4)):
        known.update(map_digest(p.to_dict()) for _, p in make_maps(old_seed, count))
    for old_seed in (20261201, 20261210):
        for family, count in (("small", 2), ("medium", 3), ("large", 3)):
            known.update(map_digest(p.to_dict()) for _, p in
                         generate_maps(count, family=family, split="test", seed=old_seed))
    model_hash = None
    if model is not None:
        raw = Path(model).read_bytes()
        payload = json.loads(raw)
        known.update(payload["training_maps"])
        known.update(payload["validation_maps"])
        model_hash = sha256(raw).hexdigest()
    if maps & known:
        raise ValueError("A board exactly matches a previous training or screening board.")
    agent = ("ab2-root-sampled:depth=1,max_depth=24,width=7,extra=0,tt_size=50000,"
             f"samples={samples}")
    plan = comparison_plan(checkpoint, agent=agent, opponent=AB2 if opponent == "ab2" else V6,
                           map_seed=map_seed, seed=seed, per_family=per_family, workers=workers,
                           max_plies=max_plies, move_time=move_time, margin=margin)
    files = [Path(__file__), ROOT / "scripts/ab2/ab2_root_sampling.py"]
    plan["ab2_sampling_source_sha256"] = {p.relative_to(ROOT).as_posix(): sha256(
        p.read_bytes().replace(b"\r\n", b"\n")).hexdigest() for p in files}
    plan["model_map_exclusion_sha256"] = model_hash
    plan["sampling_opponent"] = opponent
    return plan


def save_diagnostics(plan, checkpoint):
    results = read_games(checkpoint, plan)
    counts = {"decisions": 0, "sampled_decisions": 0, "sampled_calls": 0,
              "sampled_outcomes": 0, "completed_depth_total": 0, "bootstrap_decisions": 0,
              "changed_by_sampling": "not measured"}
    for result in results.values():
        path = Path(result["trace_file"])
        if not path.is_file():
            path = Path(checkpoint) / "traces" / path.name
        trace = json.loads(path.read_text(encoding="utf-8"))
        own = trace["job"]["a_species"]
        for turn in trace["turns"]:
            if turn["position"]["to_play"] != own:
                continue
            info = turn.get("info") or {}
            if info.get("experiment") != "ab2-root-sampled":
                raise ValueError("Trace is missing the candidate's sampling diagnostics.")
            calls, outcomes = info["sampled_calls"], info["sampled_outcomes"]
            counts["decisions"] += 1
            counts["sampled_decisions"] += bool(calls)
            counts["sampled_calls"] += calls
            counts["sampled_outcomes"] += outcomes
            counts["completed_depth_total"] += info["depth"]
            counts["bootstrap_decisions"] += bool(info["bootstrap"])
    counts["completed_games"] = len(results)
    counts["planned_games"] = len(plan["jobs"])
    counts["mean_completed_depth"] = counts["completed_depth_total"] / max(1, counts["decisions"])
    counts["note"] = "Sampling counters include work from interrupted search iterations."
    atomic_json(Path(checkpoint) / "sampling-diagnostics.json", counts)
    return counts


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--opponent", choices=("ab2", "v6"), default="ab2")
    parser.add_argument("--model", type=Path, help="Existing trained model; exclude its exact training maps")
    parser.add_argument("--samples", type=int, default=8)
    parser.add_argument("--per-family", type=int, default=4)
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--move-time", type=float, default=2.0)
    parser.add_argument("--margin", type=float, default=.5)
    parser.add_argument("--max-plies", type=int, default=200)
    parser.add_argument("--max-games", type=int)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    try:
        plan = plan_for(args.checkpoint, opponent=args.opponent, samples=args.samples, model=args.model,
                        per_family=args.per_family, workers=args.workers, move_time=args.move_time,
                        margin=args.margin, max_plies=args.max_plies)
        if (args.checkpoint / "INVALID_RUN.json").exists():
            raise ValueError("Campaign has a recorded fault or timeout; inspect it before resuming.")
        print(f"Sampled-root AB2 (samples={args.samples}) vs {args.opponent}: "
              f"{len(plan['jobs'])} games | {args.per_family*6} maps | {args.workers} workers", flush=True)
        print("Candidate score: 1 = win, .5 = draw, 0 = loss. Asymmetric maps are stress tests.", flush=True)
        if args.dry_run:
            print("Plan validated; no games started.")
            return 0

        def progress(done, total, result):
            if result is None:
                print(f"Saved {done}/{total}; waiting for games...", flush=True)
                return
            print(f"Saved {done}/{total}: {result['map_name']} candidate score {result['a_score']}", flush=True)
            bad = [key for key in ("a_stats", "b_stats") if result[key]["faults"] or result[key]["timeouts"]]
            if bad:
                atomic_json(args.checkpoint / "INVALID_RUN.json", dict(map=result["map_name"],
                            seed=result["seed"], sides=bad))
                raise ValueError("Fault or timeout in saved game; inspect before resuming.")

        original = campaign._run_job
        campaign._run_job = recorded_job
        try:
            report, interrupted = run_campaign(plan, args.checkpoint, max_games=args.max_games, progress=progress)
        finally:
            campaign._run_job = original
        write_breakdown(report, args.checkpoint)
        path = args.checkpoint / "breakdown.md"
        text = path.read_text(encoding="utf-8").replace("# V6 vs AB2 varied-map screening",
                 f"# Sampled-root AB2 vs {args.opponent}", 1).replace("scores are for V6.",
                 "scores are for sampled-root AB2.", 1)
        path.write_text(text, encoding="utf-8")
        diagnostics = save_diagnostics(plan, args.checkpoint)
        print(f"{report['status'].upper()}: {report['completed_games']}/{report['total_games']} saved", flush=True)
        print(f"Sampled decisions: {diagnostics['sampled_decisions']}/{diagnostics['decisions']}; "
              f"sampled outcomes: {diagnostics['sampled_outcomes']}", flush=True)
        print(f"Report: {path.resolve()}", flush=True)
        return 130 if interrupted else 0
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f"Comparison failed: {error}\nCompleted checkpoints are preserved.\n")


if __name__ == "__main__":
    raise SystemExit(main())
