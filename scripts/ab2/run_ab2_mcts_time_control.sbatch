#!/bin/bash
#SBATCH --job-name=ab2-mcts-time
#SBATCH --account=nlpr3
#SBATCH --partition=cpu_med
#SBATCH --cpus-per-task=6
#SBATCH --mem=8G
#SBATCH --time=03:45:00
#SBATCH --output=.local/logs/ab2-mcts-time-%A_%a.log
set -eo pipefail
cd "$SLURM_SUBMIT_DIR"
module load python/3.14.0/gcc-15.1.0
source .venv/bin/activate
checksums="${1:?Missing source checksums}"
base="${2:?Missing campaign folder}"
conditions=(hybrid-v6 time-only-v6 full-v6 hybrid-ab2 time-only-ab2)
condition="${conditions[$SLURM_ARRAY_TASK_ID]:?Invalid array index}"
sha256sum -c "$checksums"
python -B -m unittest tests.ab2_mcts_time_control_cases
run_comparison() {
  python -B scripts/ab2/compare_ab2_mcts_time_control.py --base "$base" --condition "$condition" --workers 6 "$@"
}
echo 'Starting with four games; a fault or timeout stops this pairing.'
run_comparison --max-games 4
echo 'Continuing from the checkpoints.'
run_comparison
cat "$base/$condition/breakdown.md"
cat "$base/$condition/time-control-diagnostics.json"
