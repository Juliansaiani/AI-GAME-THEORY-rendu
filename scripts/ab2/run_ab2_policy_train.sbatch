#!/bin/bash
#SBATCH --job-name=ab2-policy-gpu
#SBATCH --account=nlpr3
#SBATCH --partition=gpu_test
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=2
#SBATCH --mem=8G
#SBATCH --time=00:50:00
#SBATCH --output=.local/logs/ab2-policy-gpu-%j.log
set -eo pipefail
cd "$SLURM_SUBMIT_DIR"
module load python/3.14.0/gcc-15.1.0
source .venv/bin/activate
data_job="${1:?Specify data job ID}"
checksums="${2:?Specify submission checksum file}"
sha256sum -c "$checksums"
python -B scripts/ab2/train_ab2_policy.py --device cuda \
  --data ".local/datasets/ab2-policy-${data_job}.jsonl" \
  --output ".local/models/ab2-policy-${SLURM_JOB_ID}.json"
