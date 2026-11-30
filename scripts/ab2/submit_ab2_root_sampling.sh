#!/bin/bash
set -eo pipefail
mkdir -p .local/logs .local/jobs
for file in scripts/ab2/ab2_root_sampling.py scripts/ab2/compare_ab2_root_sampling.py \
  scripts/ab2/compare_v6_ab2_varied.py scripts/export_v6_examples.py \
  scripts/ab2/run_ab2_root_sampling.sbatch models/v6-value-night-2784267.json; do
  [[ -f "$file" ]] || { echo "Missing required file: $file" >&2; exit 1; }
done
bash -n scripts/ab2/run_ab2_root_sampling.sbatch
tracking=$(mktemp .local/jobs/ab2-root-sampling-submitted-XXXXXXXX.txt)
echo "Submission record: $tracking"
for opponent in ab2 v6; do
  job=$(sbatch --parsable scripts/ab2/run_ab2_root_sampling.sbatch "$opponent")
  job=${job%%;*}
  [[ "$job" =~ ^[0-9]+$ ]] || { echo "Invalid job ID: $job" >&2; exit 1; }
  echo "Sampled AB2 vs $opponent: $job" | tee -a "$tracking"
done
