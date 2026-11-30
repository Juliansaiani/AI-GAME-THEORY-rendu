#!/bin/bash
#SBATCH --job-name=ab2-width
#SBATCH --account=nlpr3
#SBATCH --partition=cpu_med
#SBATCH --cpus-per-task=6
#SBATCH --mem=8G
#SBATCH --time=03:45:00
#SBATCH --output=.local/logs/ab2-width-%A_%a.log
set -eo pipefail
cd "$SLURM_SUBMIT_DIR"
module load python/3.14.0/gcc-15.1.0
source .venv/bin/activate
stage="${1:?Missing stage}"
checksums="${2:?Missing checksums}"
base="${3:?Missing experiment folder}"
case "$stage" in screen|holdout) ;; *) echo "Invalid stage" >&2; exit 1 ;; esac
sha256sum -c "$checksums"
run_pair() {
  python -B scripts/ab2/overnight_ab2_width.py --base "$base" --stage "$stage" \
    --index "$SLURM_ARRAY_TASK_ID" --workers 6 "$@"
}
run_pair --max-games 4
run_pair
