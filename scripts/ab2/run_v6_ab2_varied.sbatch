#!/bin/bash
#SBATCH --job-name=v6-ab2-varied
#SBATCH --account=nlpr3
#SBATCH --partition=cpu_med
#SBATCH --cpus-per-task=6
#SBATCH --mem=8G
#SBATCH --time=03:45:00
#SBATCH --output=.local/logs/v6-ab2-varied-%j.log

set -eo pipefail
cd "$SLURM_SUBMIT_DIR"
module load python/3.14.0/gcc-15.1.0
source .venv/bin/activate

printf '%s  %s\n' \
  '9003b36fc11b37cee036f43d36735e1ff038c4e096b2f36c85511605157e83da' \
  'scripts/ab2/compare_v6_ab2_varied.py' | sha256sum -c -

checkpoint=.local/campaigns/v6-ab2-varied-20261220
echo 'Starting with up to four games; a recorded fault or timeout stops the campaign.'
python -B scripts/ab2/compare_v6_ab2_varied.py --checkpoint "$checkpoint" --max-games 4
echo 'Continuing the checkpointed 96-game campaign.'
python -B scripts/ab2/compare_v6_ab2_varied.py --checkpoint "$checkpoint"
echo 'Results:'
cat "$checkpoint/breakdown.md"
