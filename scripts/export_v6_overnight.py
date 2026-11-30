"""Validate and export one complete overnight V6 data campaign."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from campaign import atomic_json, read_games
from mapgen import generate_maps
from scripts.ab2.compare_v6_ab2_varied import AB2, V6, make_maps
from scripts.export_v6_examples import export, map_digest


def prepare(campaign, output, old_model, kind):
    campaign, output = Path(campaign), Path(output)
    plan = json.loads((campaign / "manifest.json").read_text(encoding="utf-8"))["plan"]
    opponent = {"ab2": AB2, "v5": "mcts-v5:iterations=100000"}[kind]
    if plan["agents"] != [V6, opponent]:
        raise ValueError("Campaign agent specifications do not match the intended overnight opponent.")
    games = read_games(campaign, plan)
    if (campaign / "INVALID_RUN.json").exists():
        raise ValueError("Campaign contains a recorded invalid run.")
    if len(plan["jobs"]) != 48 or len(games) != 48:
        raise ValueError("Need a complete 48-game overnight campaign before exporting.")
    maps = {map_digest(job["map"]) for job in plan["jobs"]}
    expected = {map_digest(p.to_dict()) for _, p in make_maps(20261222, 2)}
    if maps != expected or len(expected) != 12:
        raise ValueError("Campaign map set differs from the 12 intended overnight boards.")
    baseline = json.loads(Path(old_model).read_text(encoding="utf-8"))
    seen = set(baseline["training_maps"]) | set(baseline["validation_maps"])
    # Keep the current 96-game benchmark and both prior neural screening sets separate.
    held_out = {map_digest(p.to_dict()) for _, p in make_maps(20261220, 4)}
    for seed in (20261201, 20261210):
        for family, count in (("small", 2), ("medium", 3), ("large", 3)):
            held_out.update(map_digest(p.to_dict()) for _, p in
                            generate_maps(count, family=family, split="test", seed=seed))
    if maps & (seen | held_out):
        raise ValueError("An overnight board exactly matches a prior model or screening map.")
    if any(g[side]["timeouts"] or g[side]["faults"] for g in games.values()
           for side in ("a_stats", "b_stats")):
        raise ValueError("A game contains a fault or timeout.")
    completed, decisions, map_count = export(campaign, output)
    meta = dict(schema_version=1, kind=kind, agents=plan["agents"], games=completed, decisions=decisions, maps=map_count,
                dataset_sha256=sha256(output.read_bytes()).hexdigest(),
                campaign_manifest_sha256=sha256((campaign / "manifest.json").read_bytes()).hexdigest(),
                varied_source_sha256=plan["varied_source_sha256"],
                limitation="Only exact map overlap is checked; transformations are not grouped.")
    metadata = output.with_suffix(output.suffix + ".metadata.json")
    if metadata.exists():
        raise ValueError(f"Metadata already exists: {metadata}")
    atomic_json(metadata, meta)
    return meta


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("campaign", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--old-model", type=Path, required=True)
    parser.add_argument("--kind", choices=("ab2", "v5"), required=True)
    args = parser.parse_args()
    try:
        meta = prepare(args.campaign, args.output, args.old_model, args.kind)
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f"Overnight export failed: {error}\n")
    print(f"Replay verified {meta['games']} games, {meta['maps']} maps, {meta['decisions']} V6 decisions.")
    print(f"Saved {args.output}; metadata: {args.output}.metadata.json")
    print("Outcomes are sampled; chosen moves are not MCTS visit distributions.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
