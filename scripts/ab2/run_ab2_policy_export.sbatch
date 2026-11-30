#!/bin/bash
#SBATCH --job-name=ab2-policy-data
#SBATCH --account=nlpr3
#SBATCH --partition=cpu_med
#SBATCH --cpus-per-task=1
#SBATCH --mem=8G
#SBATCH --time=03:45:00
#SBATCH --output=.local/logs/ab2-policy-data-%j.log
set -eo pipefail
cd "$SLURM_SUBMIT_DIR"
module load python/3.14.0/gcc-15.1.0
source .venv/bin/activate
checksums="${1:?Specify submission checksum file}"
sha256sum -c "$checksums"
python -B scripts/ab2/export_ab2_policy.py \
  --campaigns .local/campaigns/v6-ab2-varied-20261220 .local/campaigns/v6-night-ab2-20261222 \
  --output ".local/datasets/ab2-policy-${SLURM_JOB_ID}.jsonl"
