#!/bin/bash
#SBATCH --job-name=v6-eval-night
#SBATCH --account=nlpr3
#SBATCH --partition=cpu_med
#SBATCH --cpus-per-task=4
#SBATCH --mem=8G
#SBATCH --time=03:45:00
#SBATCH --output=.local/logs/v6-eval-night-%j.log

set -eo pipefail
cd "$SLURM_SUBMIT_DIR"
module load python/3.14.0/gcc-15.1.0
source .venv/bin/activate
gpu_job="${1:?Specify GPU training job ID}"
model=".local/models/v6-value-night-${gpu_job}.json"
checkpoint=".local/campaigns/v6-night-eval-${gpu_job}"
printf '%s  %s\n' \
  '47322da0eb6079a007d3852f4ee0b33b28e377df1657a35d48742c9eaa2d957a' 'scripts/compare_v6_value_fast.py' | sha256sum -c -

run_comparison() {
  python -B scripts/compare_v6_night_eval.py --model "$model" \
    --checkpoint "$checkpoint" --workers 4 "$@"
}
run_comparison --max-games 4
python - "$checkpoint/report.json" <<'PY'
import json
import sys
with open(sys.argv[1], encoding="utf-8") as f:
    report = json.load(f)
for game in report["games"]:
    for side in ("a_stats", "b_stats"):
        if game[side]["timeouts"] or game[side]["faults"]:
            raise SystemExit("Fault or timeout in the first games; inspect the saved report.")
print("Initial games have no recorded faults or timeouts; continuing.", flush=True)
PY
run_comparison
echo "Full result: $checkpoint/report.md"
cat "$checkpoint/breakdown.md"
