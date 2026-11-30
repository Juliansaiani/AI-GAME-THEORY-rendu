"""Export replay-verified V6 decisions from recorded AB2 comparison campaigns.

These are sampled game outcomes and chosen actions, not MCTS visit targets.
See docs/V6_DATA_EXPORT.md for provenance and train/test limitations.
"""

import argparse
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from campaign import digest, read_games
from simulator import Position, get_outcome, opponent, simulate_turn


def map_digest(data):
    """Identify the exact initial board irrespective of first player or ply."""
    board = {key: data[key] for key in ("rows", "columns", "rules_profile", "cells")}
    board["cells"] = sorted(board["cells"])
    return digest(board)


def examples_for_game(job, result, trace, provenance):
    """Verify a finished game by seeded replay, then return its clean V6 examples."""
    specs = (job["a"], job["b"])
    v6_indices = [i for i, spec in enumerate(specs) if spec.partition(":")[0] == "mcts-v6"]
    if len(v6_indices) != 1:
        raise ValueError("Expected exactly one V6 agent in each game.")
    v6_species = job["a_species"] if v6_indices[0] == 0 else opponent(job["a_species"])
    for key in ("a_stats", "b_stats"):
        if result[key]["timeouts"] or result[key]["faults"]:
            raise ValueError("Game contains a fault or timeout; refusing its training labels.")
    for key in ("seed", "map_name", "a_species", "first", "i", "j", "round"):
        if trace["job"][key] != job[key] or result[key] != job[key]:
            raise ValueError(f"Trace or result differs from campaign job: {key}.")
    if trace["job"]["map"] != job["map"] or trace["job"]["settings"] != job["settings"]:
        raise ValueError("Trace map or settings differ from the campaign job.")
    for key in ("winner", "termination", "plies", "final_populations"):
        if trace["result"][key] != result[key]:
            raise ValueError(f"Trace result differs from checkpoint: {key}.")
    turns = trace["turns"]
    initial = Position.from_dict(job["map"])
    position = replace(initial, to_play=job["first"])
    rng = random.Random(job["seed"])
    decisions = []
    for turn in turns:
        if get_outcome(position, max_plies=job["settings"]["max_plies"]) is not None:
            raise ValueError("Trace continues after the game ended.")
        if turn["position"] != position.to_dict() or turn["fault"]:
            raise ValueError("Trace is discontinuous or contains a fault.")
        info = turn.get("info") or {}
        if position.to_play == v6_species:
            if info.get("version") != "v6":
                raise ValueError("Expected a V6 decision for the V6 species.")
            if not info.get("fallback", False):
                decisions.append((position.to_dict(), turn["moves"], info, turn["wall_seconds"]))
        position = simulate_turn(position, turn["moves"], rng)
    outcome = get_outcome(position, max_plies=job["settings"]["max_plies"])
    populations = {species: sum(getattr(cell, species) for cell in position.cells.values())
                   for species in ("vampires", "werewolves")}
    if (outcome is None or outcome.winner != result["winner"] or outcome.reason != result["termination"]
            or position.ply != result["plies"] or populations != result["final_populations"]):
        raise ValueError("Seeded replay does not reproduce the completed game result.")
    map_id = map_digest(job["map"])
    game_id = digest({"job": {k: v for k, v in job.items() if k != "trace_directory"},
                      "provenance": provenance})
    return [dict(schema_version=1, teacher="mcts-v6", target_kind="sampled_game_outcome",
                 policy_target_kind="chosen_move_only", game_id=game_id, map_id=map_id,
                 map_name=job["map_name"], seed=job["seed"], first=job["first"],
                 teacher_spec=specs[v6_indices[0]], opponent_spec=specs[1-v6_indices[0]],
                 settings=job["settings"], source_fingerprint=provenance,
                 source_coverage="campaign excludes V6/V5 script hashes",
                 state=state, action=moves, value_target=outcome.value_for(v6_species),
                 termination=outcome.reason, search_iterations=info.get("iterations"),
                 search_fallback=False, decision_wall_seconds=seconds)
            for state, moves, info, seconds in decisions]


def export(folder, output):
    folder, output = Path(folder), Path(output)
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    plan = manifest["plan"]
    for name in ("game.py", "combat.py", "simulator.py"):
        source_key = name if name in plan["source_sha256"] else "src/" + name
        source_path = ROOT / source_key
        if not source_path.is_file():
            source_path = ROOT / "src" / name
        current = sha256(source_path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        if plan["source_sha256"].get(source_key) != current:
            raise ValueError(f"Replay source differs from the campaign: {name}.")
    # read_games verifies stored job and result digests, independently of report.json.
    games = read_games(folder, plan)
    if not games:
        raise ValueError("No completed checkpointed games found.")
    provenance = digest({"source_sha256": plan["source_sha256"],
                         "launcher_sha256": plan.get("ab2_launcher_sha256", {})})
    lines, maps = [], set()
    for index, result in sorted(games.items()):
        trace_path = Path(result["trace_file"])
        # Permit moving the complete campaign folder to a different machine.
        if not trace_path.is_file():
            trace_path = folder / "traces" / trace_path.name
        trace = json.loads(trace_path.read_text(encoding="utf-8"))
        records = examples_for_game(plan["jobs"][index], result, trace, provenance)
        maps.add(map_digest(plan["jobs"][index]["map"]))
        lines.extend(json.dumps(record, allow_nan=False, separators=(",", ":")) for record in records)
    if not lines:
        raise ValueError("No non-fallback V6 decisions in the completed games.")
    output.parent.mkdir(parents=True, exist_ok=True)
    # x mode prevents replacing previous datasets.
    with output.open("x", encoding="utf-8", newline="\n") as stream:
        for line in lines:
            stream.write(line + "\n")
    return len(games), len(lines), len(maps)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("campaign", type=Path, help="Completed-game checkpoint directory")
    parser.add_argument("output", type=Path, help="New JSONL file; existing files are not replaced")
    args = parser.parse_args(argv)
    try:
        games, rows, maps = export(args.campaign, args.output)
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f"Export failed: {error}\n")
    print(f"Verified {games} games on {maps} exact maps; exported {rows} V6 decisions to {args.output}")
    print("Outcome labels are sampled results; actions are choices, not search-visit distributions.")
    print("Map hashes only match identical boards; keep related variations together when splitting.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
