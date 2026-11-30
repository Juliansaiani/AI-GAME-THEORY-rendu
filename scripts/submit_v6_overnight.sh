#!/bin/bash
# Run from the project directory to submit the offline experiment jobs.
set -eo pipefail
mkdir -p .local/jobs .local/logs .local/datasets .local/models
for file in \
  scripts/ab2/compare_v6_ab2_varied.py scripts/export_v6_overnight.py \
  scripts/export_v6_examples.py scripts/train_v6_value.py \
  scripts/compare_v6_value.py scripts/benchmark_v6_value.py scripts/compare_v6_value_fast.py scripts/compare_v6_night_eval.py \
  scripts/run_v6_overnight_cpu.sbatch scripts/run_v6_overnight_gpu.sbatch \
  scripts/run_v6_overnight_eval.sbatch models/v6-value-2782928.json \
  data/v6-training-20261127.jsonl \
  data/v6-diverse-controle-20261129.jsonl \
  data/v6-diverse-replies-20261129.jsonl \
  data/v6-diverse-v5-20261129.jsonl; do
  if [[ ! -f "$file" ]]; then
    echo "Missing required file: $file" >&2
    exit 1
  fi
done
for script in scripts/run_v6_overnight_cpu.sbatch scripts/run_v6_overnight_gpu.sbatch scripts/run_v6_overnight_eval.sbatch; do
  bash -n "$script"
done
tracking=$(mktemp .local/jobs/v6-night-submitted-XXXXXXXX.txt)
echo "Submission record: $tracking"
ab2=$(sbatch --parsable scripts/run_v6_overnight_cpu.sbatch ab2)
ab2=${ab2%%;*}
[[ "$ab2" =~ ^[0-9]+$ ]] || { echo "Invalid AB2 job ID: $ab2" >&2; exit 1; }
echo "AB2 data: $ab2" | tee -a "$tracking"
v5=$(sbatch --parsable scripts/run_v6_overnight_cpu.sbatch v5)
v5=${v5%%;*}
[[ "$v5" =~ ^[0-9]+$ ]] || { echo "Invalid V5 job ID: $v5" >&2; exit 1; }
echo "V5 data: $v5" | tee -a "$tracking"
gpu=$(sbatch --parsable --dependency="afterok:${ab2}:${v5}" scripts/run_v6_overnight_gpu.sbatch "$ab2" "$v5")
gpu=${gpu%%;*}
[[ "$gpu" =~ ^[0-9]+$ ]] || { echo "Invalid GPU job ID: $gpu" >&2; exit 1; }
echo "GPU training: $gpu (after both data jobs)" | tee -a "$tracking"
evaluation=$(sbatch --parsable --dependency="afterok:${gpu}" scripts/run_v6_overnight_eval.sbatch "$gpu")
evaluation=${evaluation%%;*}
[[ "$evaluation" =~ ^[0-9]+$ ]] || { echo "Invalid evaluation job ID: $evaluation" >&2; exit 1; }
echo "V6 evaluation: $evaluation (after GPU training)" | tee -a "$tracking"
echo "Expected model: .local/models/v6-value-night-${gpu}.json" | tee -a "$tracking"
echo "Expected report: .local/campaigns/v6-night-eval-${gpu}/breakdown.md" | tee -a "$tracking"
