#!/bin/bash
#SBATCH --job-name=ab2-forced-win
#SBATCH --account=nlpr3
#SBATCH --partition=cpu_med
#SBATCH --cpus-per-task=6
#SBATCH --mem=8G
#SBATCH --time=03:45:00
#SBATCH --output=.local/logs/ab2-forced-win-%j.log
set -eo pipefail
cd "$SLURM_SUBMIT_DIR"
module load python/3.14.0/gcc-15.1.0
source .venv/bin/activate
opponent="${1:?Specify ab2 or v6}"
checksums="${2:?Specify source checksum file}"
case "$opponent" in ab2|v6) ;; *) echo "Invalid opponent: $opponent" >&2; exit 1 ;; esac
sha256sum -c "$checksums"
printf '%s  %s\n' \
 '77655b7f80f6e922b5375317ce139a37034e39015d27c357cb205ffff88345c9' 'agents/ab2_controle.py' \
 'ab3602b707ec8873c4aed80563b3c8fbf0a299043085c17d50adb671ab6535d0' 'agents/ab2_risk.py' \
 '0e907a6da12e24a82fcbc23fa633f18f1c4203615b1944233ddd8ddaf7943da5' 'agents/ab2_risk_tie.py' \
 '6c9cc58114b1f010aee506043747665c995497d2d767ddce594323d31920086c' 'agents/ab2_tie.py' \
 'bed8077a39f16561f0cc666a007d19cfe92f2251559f33dbc7076f3415637ac8' 'agents/ab_variants.py' | sha256sum -c -
python -B -m unittest tests.ab2_forced_win_cases
checkpoint=".local/campaigns/ab2-forced-win-${opponent}-20270129"
run_comparison() {
  python -B scripts/ab2/compare_ab2_forced_win.py --checkpoint "$checkpoint" \
    --opponent "$opponent" --workers 6 "$@"
}
echo 'Starting four games; any recorded fault or timeout stops the run.'
run_comparison --max-games 4
echo 'Continuing the checkpointed comparison.'
run_comparison
cat "$checkpoint/breakdown.md"
cat "$checkpoint/forced-win-diagnostics.json"
