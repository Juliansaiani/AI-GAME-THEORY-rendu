#!/bin/bash
#SBATCH --job-name=v6-nn-ab2
#SBATCH --account=nlpr3
#SBATCH --partition=cpu_med
#SBATCH --cpus-per-task=6
#SBATCH --mem=8G
#SBATCH --time=03:45:00
#SBATCH --output=.local/logs/v6-nn-ab2-%j.log

set -eo pipefail
cd "$SLURM_SUBMIT_DIR"
module load python/3.14.0/gcc-15.1.0
source .venv/bin/activate
version="${1:?Specify v6 or network}"
case "$version" in v6|network) ;; *) echo "Invalid version: $version" >&2; exit 1 ;; esac
printf '%s  %s\n' \
  '17b82420790d34e0cf511a2460301ef916ae7e5bfc3422f28205777f6fa3d90c' \
  'scripts/ab2/compare_v6_nn_ab2.py' | sha256sum -c -
model=models/v6-value-night-2784267.json
checkpoint=".local/campaigns/v6-nn-ab2-${version}-20261230"
run_comparison() {
  python -B scripts/ab2/compare_v6_nn_ab2.py --model "$model" \
    --checkpoint "$checkpoint" --version "$version" --workers 6 "$@"
}
echo 'First four games; stop if any recorded fault or timeout occurs.'
run_comparison --max-games 4
echo 'Continuing the checkpointed campaign.'
run_comparison
cat "$checkpoint/breakdown.md"
