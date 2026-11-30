#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")/.."
module load python/3.14.0/gcc-15.1.0
source .venv/bin/activate
mkdir -p .local/logs .local/jobs .local/campaigns
base='.local/campaigns/ab2-mcts-time-control-20270501'
files=(scripts/ab2/ab2_mcts_time_control.py scripts/ab2/compare_ab2_mcts_time_control.py
 scripts/ab2/run_ab2_mcts_time_control.sbatch scripts/ab2/summarize_ab2_mcts_time_control.sbatch
 tests/ab2_mcts_time_control_cases.py scripts/ab2/ab2_mcts_hybrid.py scripts/ab2/screen_ab2_mcts_hybrid.py
 scripts/ab2/compare_v6_ab2_varied.py scripts/export_v6_examples.py
 scripts/mcts_v5/*.py scripts/mcts_v6/*.py *.py agents/*.py)
for file in "${files[@]}"; do
  [[ -f "$file" ]] || { echo "Missing required file: $file" >&2; exit 1; }
done
bash -n scripts/ab2/run_ab2_mcts_time_control.sbatch
bash -n scripts/ab2/summarize_ab2_mcts_time_control.sbatch
python -B -m unittest tests.ab2_mcts_time_control_cases
python -B scripts/ab2/compare_ab2_mcts_time_control.py --base "$base" --preflight
checksums=$(mktemp .local/jobs/ab2-mcts-time-sources-XXXXXXXX.sha256)
tracking=$(mktemp .local/jobs/ab2-mcts-time-submitted-XXXXXXXX.txt)
sha256sum "${files[@]}" > "$checksums"
echo "Submission record: $tracking"
echo "Source checksums: $checksums" | tee -a "$tracking"
array=$(sbatch --parsable --array='0-4%2' scripts/ab2/run_ab2_mcts_time_control.sbatch "$checksums" "$base")
array=${array%%;*}
[[ "$array" =~ ^[0-9]+$ ]] || { echo "Unexpected array ID: $array" >&2; exit 1; }
echo "Five comparisons, at most two running at once: $array" | tee -a "$tracking"
summary=$(sbatch --parsable --dependency="afterany:$array" scripts/ab2/summarize_ab2_mcts_time_control.sbatch "$checksums" "$base")
summary=${summary%%;*}
[[ "$summary" =~ ^[0-9]+$ ]] || { echo "Array $array submitted; unexpected summary ID: $summary" >&2; exit 1; }
echo "Summary job: $summary" | tee -a "$tracking"
echo "Expected report: $base/summary.md" | tee -a "$tracking"
