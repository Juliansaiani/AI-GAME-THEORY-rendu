#!/bin/bash
#SBATCH --job-name=v6-fast-value
#SBATCH --account=nlpr3
#SBATCH --partition=cpu_med
#SBATCH --cpus-per-task=4
#SBATCH --mem=8G
#SBATCH --time=03:30:00
#SBATCH --output=.local/logs/v6-fast-value-%j.log

set -eo pipefail
cd "$SLURM_SUBMIT_DIR"
module load python/3.14.0/gcc-15.1.0
source .venv/bin/activate

printf '%s  %s\n' \
  '6e15cd3959b19c7c2ef9a7306043b7675eea658d7f87ef0e81c06a2ebcba16f9' 'scripts/compare_v6_value_fast.py' \
  'ec9c8dc1c5aa25e9c5f2d8b7b825ea81c78fe64760945fb948f2660266eb2974' 'scripts/compare_v6_value.py' \
  '4df85f71ef45a34ab8e82afaa9b097b219acf36ccda14c210c8cb5fdfbbd3bb9' 'models/v6-value-2782928.json' | sha256sum -c -

model=models/v6-value-2782928.json
echo 'Checking prediction accuracy and CPU inference speed...'
python -B scripts/compare_v6_value_fast.py --model "$model" --benchmark-data \
  data/v6-training-20261127.jsonl \
  data/v6-diverse-controle-20261129.jsonl \
  data/v6-diverse-replies-20261129.jsonl \
  data/v6-diverse-v5-20261129.jsonl

run_comparison() {
  local opponent="$1"
  local campaign=".local/campaigns/v6-fast-vs-${opponent}-20261210"
  echo "Starting fast network vs ${opponent}; first four games are a safety check."
  python -B scripts/compare_v6_value_fast.py --model "$model" --opponent "$opponent" \
    --checkpoint "$campaign" --workers 4 --max-games 4
  python - "$campaign/report.json" <<'PY'
import json
import sys
with open(sys.argv[1], encoding="utf-8") as f:
    report = json.load(f)
problems = []
for game in report["games"]:
    for side in ("a_stats", "b_stats"):
        stats = game[side]
        if stats["timeouts"] or stats["faults"]:
            problems.append((game["map_name"], side, stats["timeouts"], stats["faults"]))
if problems:
    print("Stopping after initial games due to faults or timeouts:", problems, flush=True)
    raise SystemExit(1)
print("Initial games: no recorded faults or timeouts. Continuing.", flush=True)
PY
  python -B scripts/compare_v6_value_fast.py --model "$model" --opponent "$opponent" \
    --checkpoint "$campaign" --workers 4
}

run_comparison network
run_comparison v6

python - <<'PY'
import json
for opponent in ("network", "v6"):
    path = f".local/campaigns/v6-fast-vs-{opponent}-20261210/report.json"
    with open(path, encoding="utf-8") as f:
        report = json.load(f)
    games = report["games"]
    scores = [game["a_score"] for game in games]
    print(f"\nFast network vs {opponent}: {scores.count(1)} wins, {scores.count(.5)} draws, {scores.count(0)} losses")
    for name, key in (("fast", "a_stats"), (opponent, "b_stats")):
        stats = [game[key] for game in games]
        seconds = [value for s in stats for value in s["seconds"]]
        iterations = sum(s["search"].get("iterations", 0) for s in stats)
        faults = sum(len(s["faults"]) for s in stats)
        timeouts = sum(s["timeouts"] for s in stats)
        print(f"  {name}: {len(seconds)} decisions, {iterations / max(1, len(seconds)):.1f} iterations/decision, "
              f"max {max(seconds, default=0):.3f}s, {timeouts} timeouts, {faults} faults")
    print("  Per-map report:", path.replace("report.json", "report.md"))
PY
