#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")/.."
module load python/3.14.0/gcc-15.1.0
source .venv/bin/activate
mkdir -p .local/logs .local/jobs .local/campaigns
base='.local/campaigns/ab2-width-overnight-20270331'
files=(scripts/ab2/overnight_ab2_width.py scripts/ab2/run_ab2_width_overnight.sbatch
 scripts/ab2/run_ab2_width_step.sbatch scripts/ab2/compare_v6_ab2_varied.py scripts/export_v6_examples.py
 scripts/mcts_v5/*.py scripts/mcts_v6/*.py *.py agents/*.py)
for file in "${files[@]}"; do
  [[ -f "$file" ]] || { echo "Missing required file: $file" >&2; exit 1; }
done
bash -n scripts/ab2/run_ab2_width_overnight.sbatch
bash -n scripts/ab2/run_ab2_width_step.sbatch
python -B scripts/ab2/overnight_ab2_width.py --base "$base" --stage preflight
checksums=$(mktemp .local/jobs/ab2-width-sources-XXXXXXXX.sha256)
tracking=$(mktemp .local/jobs/ab2-width-submitted-XXXXXXXX.txt)
sha256sum "${files[@]}" > "$checksums"
echo "Submission record: $tracking"
echo "Source checksums: $checksums" | tee -a "$tracking"
screen=$(sbatch --parsable --array='0-6%2' scripts/ab2/run_ab2_width_overnight.sbatch screen "$checksums" "$base")
screen=${screen%%;*}
[[ "$screen" =~ ^[0-9]+$ ]] || { echo "Unexpected screen ID: $screen" >&2; exit 1; }
echo "Selection games: $screen" | tee -a "$tracking"
select=$(sbatch --parsable --kill-on-invalid-dep=yes --dependency="afterok:$screen" scripts/ab2/run_ab2_width_step.sbatch select "$checksums" "$base")
select=${select%%;*}
[[ "$select" =~ ^[0-9]+$ ]] || { echo "Screen submitted as $screen; unexpected selection ID: $select" >&2; exit 1; }
echo "Select candidate: $select" | tee -a "$tracking"
holdout=$(sbatch --parsable --kill-on-invalid-dep=yes --array='0-2%2' --dependency="afterok:$select" scripts/ab2/run_ab2_width_overnight.sbatch holdout "$checksums" "$base")
holdout=${holdout%%;*}
[[ "$holdout" =~ ^[0-9]+$ ]] || { echo "Selection submitted as $select; unexpected holdout ID: $holdout" >&2; exit 1; }
echo "Fresh-map validation (skips if none qualifies): $holdout" | tee -a "$tracking"
summary=$(sbatch --parsable --kill-on-invalid-dep=yes --dependency="afterok:$select,afterany:$holdout" scripts/ab2/run_ab2_width_step.sbatch summary "$checksums" "$base")
summary=${summary%%;*}
[[ "$summary" =~ ^[0-9]+$ ]] || { echo "Holdout submitted as $holdout; unexpected summary ID: $summary" >&2; exit 1; }
echo "Summary: $summary" | tee -a "$tracking"
echo "Expected report: $base/summary.md" | tee -a "$tracking"
