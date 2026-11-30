#!/bin/bash
#SBATCH --job-name=v6-nn-summary
#SBATCH --account=nlpr3
#SBATCH --partition=cpu_short
#SBATCH --cpus-per-task=1
#SBATCH --mem=2G
#SBATCH --time=00:05:00
#SBATCH --output=.local/logs/v6-nn-summary-%j.log

set -eo pipefail
cd "$SLURM_SUBMIT_DIR"
module load python/3.14.0/gcc-15.1.0
source .venv/bin/activate
mkdir -p .local/reports
report=".local/reports/v6-nn-ab2-${SLURM_JOB_ID}.md"
python -B scripts/ab2/compare_v6_nn_ab2.py --summary \
  .local/campaigns/v6-nn-ab2-v6-20261230 \
  .local/campaigns/v6-nn-ab2-network-20261230 | tee "$report"
echo "Report: $report"
