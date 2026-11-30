#!/bin/bash
#SBATCH --job-name=v6-data-night
#SBATCH --account=nlpr3
#SBATCH --partition=cpu_med
#SBATCH --cpus-per-task=4
#SBATCH --mem=8G
#SBATCH --time=03:45:00
#SBATCH --output=.local/logs/v6-data-night-%j.log

set -eo pipefail
cd "$SLURM_SUBMIT_DIR"
module load python/3.14.0/gcc-15.1.0
source .venv/bin/activate
kind="${1:?Specify ab2 or v5}"
case "$kind" in
  ab2) opponent='ab2controle:depth=1,max_depth=24,width=7,extra=0,tt_size=50000' ;;
  v5) opponent='mcts-v5:iterations=100000' ;;
  *) echo 'Unknown opponent: use ab2 or v5' >&2; exit 1 ;;
esac
printf '%s  %s\n' \
  '9003b36fc11b37cee036f43d36735e1ff038c4e096b2f36c85511605157e83da' 'scripts/ab2/compare_v6_ab2_varied.py' \
  'bc48fb397c5a855ea9283618e17e99c4c7477707ad53e22125ca40681945dda5' 'scripts/export_v6_overnight.py' | sha256sum -c -

checkpoint=".local/campaigns/v6-night-${kind}-20261222"
dataset=".local/datasets/v6-night-${kind}-${SLURM_JOB_ID}.jsonl"
python -B scripts/ab2/compare_v6_ab2_varied.py \
  --checkpoint "$checkpoint" --opponent "$opponent" --map-seed 20261222 \
  --seed 20261223 --per-family 2 --workers 4
python -B scripts/export_v6_overnight.py "$checkpoint" "$dataset" \
  --old-model models/v6-value-2782928.json --kind "$kind"
