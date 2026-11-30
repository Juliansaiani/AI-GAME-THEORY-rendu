#!/bin/bash
#SBATCH --job-name=twilight-summary
#SBATCH --account=nlpr3
#SBATCH --partition=cpu_short
#SBATCH --cpus-per-task=1
#SBATCH --mem=2G
#SBATCH --time=00:05:00
#SBATCH --output=.local/logs/twilight-summary-%j.log
set -eo pipefail
cd "$SLURM_SUBMIT_DIR"
module load python/3.14.0/gcc-15.1.0
source .venv/bin/activate
sha256sum -c "${1:?Missing checksum file}"
python -B scripts/overnight_round_robin.py --base "${2:?Missing tournament folder}" --summary
