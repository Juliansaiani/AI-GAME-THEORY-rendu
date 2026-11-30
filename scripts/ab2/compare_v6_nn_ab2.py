"""Matched V6 and neural-candidate campaigns against AB2 on new boards.

The same boards, roles and RNG seeds are used in both campaigns. Identical
seeds do not guarantee identical stochastic outcomes after games diverge.
"""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

import campaign
import scripts.compare_v6_value_fast  # Register the candidate in spawn workers.
from campaign import atomic_json, read_games, run_campaign
from mapgen import generate_maps
from scripts.ab2.compare_v6_ab2_varied import AB2, comparison_plan, make_maps, recorded_job, write_breakdown
from scripts.export_v6_examples import map_digest

DEFAULT_MAP_SEED = 20261230
DEFAULT_BATTLE_SEED = 20261231


def build_plan(model, checkpoint, *, version, per_family=4, workers=6,
               iterations=100000, map_seed=DEFAULT_MAP_SEED, seed=DEFAULT_BATTLE_SEED,
               opponent=AB2, move_time=2.0, margin=.5, max_plies=200):
    if version not in ("v6", "network"):
        raise ValueError("version must be v6 or network")
    model = Path(model).resolve()
    raw = model.read_bytes()
    payload = json.loads(raw)
    if not isinstance(payload.get("training_maps"), list) or not isinstance(payload.get("validation_maps"), list):
        raise ValueError("Model must contain exact training and validation map IDs.")
    known = set(payload["training_maps"]) | set(payload["validation_maps"])
    for previous_seed, count in ((20261220, 4), (20261224, 2)):
        known.update(map_digest(pos.to_dict()) for _, pos in make_maps(previous_seed, count))
    for previous_seed in (20261201, 20261210):
        for family, count in (("small", 2), ("medium", 3), ("large", 3)):
            known.update(map_digest(pos.to_dict()) for _, pos in
                         generate_maps(count, family=family, split="test", seed=previous_seed))
    if any(map_digest(pos.to_dict()) in known for _, pos in make_maps(map_seed, per_family)):
        raise ValueError("Evaluation map exactly matches a training, validation or earlier screening map.")
    model_hash = sha256(raw).hexdigest()
    neural_spec = (f"mcts-v6-value-fast:model={str(model)!r},model_sha256={model_hash!r},"
                   f"weight=0.25,iterations={iterations}")
    agent = neural_spec if version == "network" else f"mcts-v6:iterations={iterations}"
    plan = comparison_plan(checkpoint, agent=agent, opponent=opponent, map_seed=map_seed,
                           seed=seed, per_family=per_family, workers=workers,
                           max_plies=max_plies, move_time=move_time, margin=margin)
    sources = [Path(__file__), ROOT / "scripts/compare_v6_value_fast.py",
               ROOT / "scripts/compare_v6_value.py", ROOT / "scripts/benchmark_v6_value.py",
               ROOT / "scripts/train_v6_value.py"]
    plan["neural_source_sha256"] = {p.relative_to(ROOT).as_posix(): sha256(
        p.read_bytes().replace(b"\r\n", b"\n")).hexdigest() for p in sources}
    plan["model_sha256"] = model_hash
    plan["candidate_version"] = version
    return plan


def validated_results(folder):
    folder = Path(folder)
    plan = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))["plan"]
    games = read_games(folder, plan)
    if (folder / "INVALID_RUN.json").exists() or len(games) != len(plan["jobs"]):
        raise ValueError(f"Campaign incomplete or invalid: {folder}")
    if any(g[side]["faults"] or g[side]["timeouts"] for g in games.values()
           for side in ("a_stats", "b_stats")):
        raise ValueError(f"Campaign contains faults or timeouts: {folder}")
    return plan, games


def summarize(baseline_dir, neural_dir):
    first, baseline = validated_results(baseline_dir)
    second, neural = validated_results(neural_dir)
    if first["candidate_version"] != "v6" or second["candidate_version"] != "network":
        raise ValueError("Expected V6 baseline first and neural campaign second.")
    for key in ("model_sha256", "source_sha256", "varied_source_sha256", "neural_source_sha256", "python_version", "workers"):
        if first[key] != second[key]:
            raise ValueError(f"Campaign fingerprints differ: {key}")
    if first["agents"][1] != second["agents"][1] or len(first["jobs"]) != len(second["jobs"]):
        raise ValueError("Opponents or job counts differ.")
    fields = ("map_name", "map", "round", "a_species", "first", "seed", "settings")
    groups = {}
    for index in range(len(first["jobs"])):
        a, b = first["jobs"][index], second["jobs"][index]
        if any(a[key] != b[key] for key in fields):
            raise ValueError(f"Game conditions differ at index {index}.")
        kind, family, _ = a["map_name"].split("-", 2)
        for group in ("all", kind, family, f"{kind} {family}"):
            groups.setdefault(group, []).append((baseline[index]["a_score"], neural[index]["a_score"]))
    lines = ["# Matched V6 and neural candidate against the same opponent", "",
             "Scores count a draw as half. Positive difference favors the neural candidate.", "",
             "| Group | Games each | V6 score | Network score | Difference |",
             "|---|---:|---:|---:|---:|"]
    for name, pairs in sorted(groups.items()):
        old = sum(x for x, _ in pairs) / len(pairs)
        new = sum(y for _, y in pairs) / len(pairs)
        lines.append(f"| {name} | {len(pairs)} | {old:.3f} | {new:.3f} | {new-old:+.3f} |")
    lines += ["", "Conditions use the same maps, roles and seeds; game trajectories and battle outcomes can differ.",
              "Four games per map are clustered observations; this screening does not prove a strength difference.",
              "Generated asymmetric boards are stress tests, not confirmed tournament-map samples."]
    return "\n".join(lines) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--summary", nargs=2, type=Path, metavar=("V6_CAMPAIGN", "NETWORK_CAMPAIGN"))
    parser.add_argument("--model", type=Path)
    parser.add_argument("--checkpoint", type=Path)
    parser.add_argument("--version", choices=("v6", "network"))
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--per-family", type=int, default=4)
    parser.add_argument("--iterations", type=int, default=100000)
    parser.add_argument("--opponent", default=AB2)
    parser.add_argument("--move-time", type=float, default=2.0)
    parser.add_argument("--margin", type=float, default=.5)
    parser.add_argument("--max-plies", type=int, default=200)
    parser.add_argument("--max-games", type=int)
    args = parser.parse_args(argv)
    try:
        if args.summary:
            print(summarize(*args.summary))
            return 0
        if not args.model or not args.checkpoint or not args.version:
            raise ValueError("A campaign needs --model, --checkpoint and --version.")
        plan = build_plan(args.model, args.checkpoint, version=args.version, per_family=args.per_family,
                          workers=args.workers, iterations=args.iterations, opponent=args.opponent,
                          move_time=args.move_time, margin=args.margin, max_plies=args.max_plies)
        if (args.checkpoint / "INVALID_RUN.json").exists():
            raise ValueError("Campaign has a recorded fault or timeout; inspect it first.")
        print(f"{args.version} vs {args.opponent}: {len(plan['jobs'])} games on {args.per_family*6} maps", flush=True)
        print("Scores are for the first agent; asymmetric boards are stress tests.", flush=True)

        def progress(done, total, result):
            if result is None:
                print(f"Saved {done}/{total}; waiting for games...", flush=True)
                return
            print(f"Saved {done}/{total}: {result['map_name']} score {result['a_score']}", flush=True)
            bad = [s for s in ("a_stats", "b_stats") if result[s]["faults"] or result[s]["timeouts"]]
            if bad:
                atomic_json(args.checkpoint / "INVALID_RUN.json", dict(map=result["map_name"], seed=result["seed"], sides=bad))
                raise ValueError("Fault or timeout; inspect the saved result before resuming.")

        original = campaign._run_job
        campaign._run_job = recorded_job
        try:
            report, interrupted = run_campaign(plan, args.checkpoint, max_games=args.max_games, progress=progress)
        finally:
            campaign._run_job = original
        write_breakdown(report, args.checkpoint)
        breakdown = args.checkpoint / "breakdown.md"
        text = breakdown.read_text(encoding="utf-8").replace(
            "# V6 vs AB2 varied-map screening", f"# {args.version} vs AB2", 1).replace(
            "scores are for V6.", f"scores are for {args.version}.", 1)
        breakdown.write_text(text, encoding="utf-8")
        print(f"{report['status'].upper()}: {report['completed_games']}/{report['total_games']} saved", flush=True)
        return 130 if interrupted else 0
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f"Comparison failed: {error}\nCompleted checkpoints are preserved.\n")


if __name__ == "__main__":
    raise SystemExit(main())
