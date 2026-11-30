#!/bin/bash
set -eo pipefail
mkdir -p .local/logs .local/jobs .local/reports
for file in scripts/ab2/compare_v6_nn_ab2.py scripts/ab2/run_v6_nn_ab2.sbatch \
            scripts/ab2/summarize_v6_nn_ab2.sbatch models/v6-value-night-2784267.json; do
  [[ -f "$file" ]] || { echo "Missing $file" >&2; exit 1; }
done
bash -n scripts/ab2/run_v6_nn_ab2.sbatch
bash -n scripts/ab2/summarize_v6_nn_ab2.sbatch
tracking=$(mktemp .local/jobs/v6-nn-ab2-submitted-XXXXXXXX.txt)
echo "Submission record: $tracking"
baseline=$(sbatch --parsable scripts/ab2/run_v6_nn_ab2.sbatch v6)
baseline=${baseline%%;*}
[[ "$baseline" =~ ^[0-9]+$ ]] || { echo "Invalid job ID: $baseline" >&2; exit 1; }
echo "V6 vs AB2: $baseline" | tee -a "$tracking"
network=$(sbatch --parsable scripts/ab2/run_v6_nn_ab2.sbatch network)
network=${network%%;*}
[[ "$network" =~ ^[0-9]+$ ]] || { echo "Invalid job ID: $network" >&2; exit 1; }
echo "Network vs AB2: $network" | tee -a "$tracking"
summary=$(sbatch --parsable --dependency="afterok:${baseline}:${network}" scripts/ab2/summarize_v6_nn_ab2.sbatch)
summary=${summary%%;*}
[[ "$summary" =~ ^[0-9]+$ ]] || { echo "Invalid summary ID: $summary" >&2; exit 1; }
echo "Summary: $summary (after both campaigns)" | tee -a "$tracking"
echo "Expected report: .local/reports/v6-nn-ab2-${summary}.md" | tee -a "$tracking"
