#!/bin/bash
#SBATCH --job-name=final-hybrid
#SBATCH --account=nlpr3
#SBATCH --partition=cpu_short
#SBATCH --cpus-per-task=6
#SBATCH --mem=8G
#SBATCH --time=00:55:00
#SBATCH --output=.local/logs/final-hybrid-%A_%a.log
set -eo pipefail
cd "$SLURM_SUBMIT_DIR"
module load python/3.14.0/gcc-15.1.0
source .venv/bin/activate
checksums="${1:?Missing checksums}"
conditions=(upgrade-hybrid upgrade-ab2 hybrid-ab2)
condition="${conditions[$SLURM_ARRAY_TASK_ID]:?Invalid task index}"
sha256sum -c "$checksums"
python -B -m unittest tests.hybrid_root_win_cases tests.ab2_forced_win_cases
python -B scripts/screen_final_hybrid.py --condition "$condition" --workers 6 --max-games 4
python -B scripts/screen_final_hybrid.py --condition "$condition" --workers 6
base=".local/campaigns/final-hybrid-root-win-${condition}-20271129"
cat "$base/breakdown.md"
cat "$base/root-win-diagnostics.json"
