#!/bin/bash
#SBATCH --job-name=twilight-round
#SBATCH --account=nlpr3
#SBATCH --partition=cpu_med
#SBATCH --cpus-per-task=6
#SBATCH --mem=8G
#SBATCH --time=03:45:00
#SBATCH --output=.local/logs/twilight-round-%A_%a.log
set -eo pipefail
cd "$SLURM_SUBMIT_DIR"
module load python/3.14.0/gcc-15.1.0
source .venv/bin/activate
checksums="${1:?Missing source checksum file}"
base="${2:?Missing tournament folder}"
value="${3:?Missing V6 model}"
policy="${4:?Missing AB2 model}"
sha256sum -c "$checksums"
run_pair() {
  python -B scripts/overnight_round_robin.py --base "$base" --pair "$SLURM_ARRAY_TASK_ID" \
    --value-model "$value" --policy-model "$policy" --workers 6 "$@"
}
echo 'First four games; a recorded timeout or fault stops this pairing.'
run_pair --max-games 4
echo 'Continuing from the checkpoints.'
run_pair
