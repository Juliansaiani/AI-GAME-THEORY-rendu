#!/bin/bash
#SBATCH --job-name=ab2-width-step
#SBATCH --account=nlpr3
#SBATCH --partition=cpu_short
#SBATCH --cpus-per-task=1
#SBATCH --mem=2G
#SBATCH --time=00:05:00
#SBATCH --output=.local/logs/ab2-width-step-%j.log
set -eo pipefail
cd "$SLURM_SUBMIT_DIR"
module load python/3.14.0/gcc-15.1.0
source .venv/bin/activate
stage="${1:?Missing step}"
case "$stage" in select|summary) ;; *) echo 'Invalid step' >&2; exit 1 ;; esac
sha256sum -c "${2:?Missing checksums}"
python -B scripts/ab2/overnight_ab2_width.py --base "${3:?Missing experiment folder}" --stage "$stage"
