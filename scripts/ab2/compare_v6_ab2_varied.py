"""Checkpointed V6 vs AB2 on varied generated maps, with full turn traces.

Scores are always from V6's perspective. Asymmetric boards are stress tests:
their admissibility and frequency in the actual tournament are not confirmed.
"""

import argparse
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
import random
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

import campaign
import tournament
import scripts.mcts_v6
from agents import make_agent
from campaign import atomic_json, make_plan, run_campaign
from game import distance
from mapgen import mirror, random_map
from scripts.export_v6_examples import map_digest

V6 = "mcts-v6:iterations=100000"
AB2 = "ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000"


def point_symmetric(position):
    for coordinate, cell in position.cells.items():
        other = position.cells.get(mirror(coordinate, position.rows, position.columns))
        if other is None or (cell.humans, cell.vampires, cell.werewolves) != (
                other.humans, other.werewolves, other.vampires):
            return False
    return True


def asymmetric_map(position, rng, mode):
    """Move villages, one starting army, or both, keeping initial populations."""
    cells = dict(position.cells)
    all_coordinates = [(x, y) for x in range(position.columns) for y in range(position.rows)]

    def empty():
        return [p for p in all_coordinates if p not in cells]

    if mode in ("villages", "both"):
        villages = [p for p, cell in sorted(cells.items()) if cell.humans]
        for source in rng.sample(villages, min(2, len(villages))):
            target = rng.choice(empty())
            cells[target] = cells.pop(source)
    if mode in ("home", "both"):
        source = next(p for p, cell in cells.items() if cell.werewolves)
        enemy = next(p for p, cell in cells.items() if cell.vampires)
        destinations = [p for p in empty() if distance(p, enemy) >= 2]
        if not destinations:
            raise ValueError("Could not generate a non-adjacent starting position.")
        target = rng.choice(destinations)
        cells[target] = cells.pop(source)
    result = replace(position, cells=cells)
    if point_symmetric(result):
        raise ValueError("Generated stress-test map remained point-symmetric.")
    return result


def make_maps(seed=20261220, per_family=4):
    if type(per_family) is not int or per_family < 1:
        raise ValueError("per-family must be positive.")
    result, seen = [], set()
    for family_index, family in enumerate(("small", "medium", "large")):
        for kind in ("symmetric", "asymmetric"):
            for index in range(per_family):
                map_seed = seed * 1_000_000 + family_index * 100_000 + (50_000 if kind == "asymmetric" else 0) + index
                rng = random.Random(map_seed)
                position = random_map(rng, family)
                if kind == "asymmetric":
                    position = asymmetric_map(position, rng, ("villages", "home", "both", "both")[index % 4])
                elif not point_symmetric(position):
                    raise ValueError("Expected a point-symmetric generated map.")
                identity = map_digest(position.to_dict())
                if identity in seen:
                    raise ValueError("Generated identical maps; use another seed.")
                seen.add(identity)
                result.append((f"{kind}-{family}-{map_seed}", position))
    return result


def recorded_job(job):
    """Capture both players' choices for later replay and diagnosis."""
    original, turns = tournament.safe_choose, []

    def record(agent, position, context):
        wall, cpu = time.perf_counter(), time.process_time()
        moves, fault = original(agent, position, context)
        turns.append(dict(position=position.to_dict(), moves=moves, fault=fault,
                          info=agent.info, wall_seconds=time.perf_counter()-wall,
                          cpu_seconds=time.process_time()-cpu))
        return moves, fault

    tournament.safe_choose = record
    try:
        result = tournament._run_job(job)
    finally:
        tournament.safe_choose = original
    target = Path(job["trace_directory"]) / f"{time.time_ns()}-{job['seed']}.json"
    result["trace_file"] = str(target)
    atomic_json(target, dict(job=job, result=result, turns=turns))
    return result


def comparison_plan(checkpoint, *, opponent=AB2, agent=V6, map_seed=20261220,
                    seed=20261221, per_family=4, workers=6, rounds=1,
                    max_plies=200, move_time=2.0, margin=0.5):
    for spec in (agent, opponent):
        make_agent(spec)
    maps = make_maps(map_seed, per_family)
    plan = make_plan([agent, opponent], maps, seed=seed, workers=workers, rounds=rounds,
                     max_plies=max_plies, move_time=move_time, margin=margin)
    paths = [Path(__file__), ROOT / "scripts/export_v6_examples.py",
             *sorted((ROOT / "scripts/mcts_v5").glob("*.py")),
             *sorted((ROOT / "scripts/mcts_v6").glob("*.py"))]
    plan["varied_source_sha256"] = {
        p.relative_to(ROOT).as_posix(): sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        for p in paths}
    plan["map_design"] = "generated stress tests; tournament distribution and asymmetric admissibility unconfirmed"
    for job in plan["jobs"]:
        job["trace_directory"] = str((Path(checkpoint) / "traces").resolve())
    return plan


def write_breakdown(report, checkpoint):
    groups = {}
    for game in report["games"]:
        kind, family, _ = game["map_name"].split("-", 2)
        for group in (kind, family, f"{kind} {family}", "all"):
            groups.setdefault(group, []).append(game)
    lines = ["# V6 vs AB2 varied-map screening", "",
             f"{report['completed_games']}/{report['total_games']} completed; scores are for V6.", "",
             "| Group | Games | Wins | Draws | Losses | Score |",
             "|---|---:|---:|---:|---:|---:|"]
    for name, games in sorted(groups.items()):
        scores = [g["a_score"] for g in games]
        lines.append(f"| {name} | {len(scores)} | {scores.count(1)} | {scores.count(.5)} | "
                     f"{scores.count(0)} | {sum(scores)/len(scores):.3f} |")
    lines.extend(["", "Generated asymmetric boards are stress tests; tournament distribution is unknown.",
                  "Results are grouped over maps and roles; four games per map are not independent evidence of strength."])
    (Path(checkpoint) / "breakdown.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--opponent", default=AB2)
    parser.add_argument("--agent", default=V6)
    parser.add_argument("--map-seed", type=int, default=20261220)
    parser.add_argument("--seed", type=int, default=20261221)
    parser.add_argument("--per-family", type=int, default=4)
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--rounds", type=int, default=1)
    parser.add_argument("--max-plies", type=int, default=200)
    parser.add_argument("--move-time", type=float, default=2.0)
    parser.add_argument("--margin", type=float, default=.5)
    parser.add_argument("--max-games", type=int)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    try:
        plan = comparison_plan(args.checkpoint, opponent=args.opponent, agent=args.agent,
                               map_seed=args.map_seed, seed=args.seed, per_family=args.per_family,
                               workers=args.workers, rounds=args.rounds, max_plies=args.max_plies,
                               move_time=args.move_time, margin=args.margin)
        print(f"Agents: {args.agent} vs {args.opponent}", flush=True)
        print(f"{len(plan['jobs'])} games | {args.per_family * 6} maps | {args.workers} workers", flush=True)
        print("V6 is first: score 1 = V6 win, .5 = draw, 0 = V6 loss.", flush=True)
        print("Generated asymmetric layouts are stress tests, not verified tournament maps.", flush=True)
        if args.dry_run:
            print("Plan validated; no games or checkpoint files written.")
            return 0
        if (args.checkpoint / "INVALID_RUN.json").exists():
            raise ValueError("This campaign has a recorded fault or timeout; inspect it before starting a new campaign.")

        def progress(done, total, result):
            if result is None:
                print(f"Saved {done}/{total}; workers running...", flush=True)
                return
            print(f"Saved {done}/{total}: {result['map_name']} V6 score {result['a_score']}", flush=True)
            invalid = [side for side in ("a_stats", "b_stats")
                       if result[side]["faults"] or result[side]["timeouts"]]
            if invalid:
                atomic_json(args.checkpoint / "INVALID_RUN.json", dict(map=result["map_name"],
                            seed=result["seed"], sides=invalid))
                raise ValueError("A fault or timeout occurred; saved game needs inspection.")

        original = campaign._run_job
        campaign._run_job = recorded_job
        try:
            report, interrupted = run_campaign(plan, args.checkpoint,
                                               max_games=args.max_games, progress=progress)
        finally:
            campaign._run_job = original
        write_breakdown(report, args.checkpoint)
        print(f"{report['status'].upper()}: {report['completed_games']}/{report['total_games']} games saved.", flush=True)
        print(f"Breakdown: {args.checkpoint.resolve() / 'breakdown.md'}", flush=True)
        return 130 if interrupted else 0
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"Comparison failed: {error}\nCompleted checkpoints are preserved.\n")


if __name__ == "__main__":
    raise SystemExit(main())
