#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")/.."
module load python/3.14.0/gcc-15.1.0
source .venv/bin/activate
mkdir -p .local/logs .local/jobs .local/campaigns
base=".local/campaigns/overnight-round-robin-20270301"
value="models/v6-value-night-2784267.json"
policy="models/ab2-policy-2788914.json"
files=(scripts/overnight_round_robin.py scripts/run_overnight_round_robin.sbatch
 scripts/summarize_overnight_round_robin.sbatch scripts/ab2/ab2_mcts_hybrid.py
 scripts/ab2/screen_ab2_mcts_hybrid.py scripts/ab2/ab2_policy_agent.py scripts/ab2/ab2_policy_features.py
 scripts/compare_v6_value_fast.py scripts/compare_v6_value.py scripts/benchmark_v6_value.py
 scripts/train_v6_value.py scripts/ab2/compare_v6_ab2_varied.py scripts/export_v6_examples.py
 scripts/mcts_v5/*.py scripts/mcts_v6/*.py *.py agents/*.py "$value" "$policy")
for file in "${files[@]}"; do
  [[ -f "$file" ]] || { echo "Missing required file: $file" >&2; exit 1; }
done
bash -n scripts/run_overnight_round_robin.sbatch
bash -n scripts/summarize_overnight_round_robin.sbatch
python -B scripts/overnight_round_robin.py --base "$base" --value-model "$value" --policy-model "$policy" --preflight
checksums=$(mktemp .local/jobs/twilight-round-sources-XXXXXXXX.sha256)
tracking=$(mktemp .local/jobs/twilight-round-submitted-XXXXXXXX.txt)
sha256sum "${files[@]}" > "$checksums"
echo "Submission record: $tracking"
echo "Source checksums: $checksums" | tee -a "$tracking"
array=$(sbatch --parsable --array='0-14%5' scripts/run_overnight_round_robin.sbatch "$checksums" "$base" "$value" "$policy")
array=${array%%;*}
[[ "$array" =~ ^[0-9]+$ ]] || { echo "Unexpected array ID: $array" >&2; exit 1; }
echo "15 pairings, maximum 5 running at once: $array" | tee -a "$tracking"
summary=$(sbatch --parsable --dependency="afterany:$array" scripts/summarize_overnight_round_robin.sbatch "$checksums" "$base")
summary=${summary%%;*}
[[ "$summary" =~ ^[0-9]+$ ]] || { echo "Array submitted as $array, but summary submission returned: $summary" >&2; exit 1; }
echo "Summary job: $summary" | tee -a "$tracking"
echo "Expected report: $base/summary.md" | tee -a "$tracking"
