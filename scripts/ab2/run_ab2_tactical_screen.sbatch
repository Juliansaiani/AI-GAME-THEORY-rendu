#!/bin/bash
#SBATCH --job-name=ab2-tactics-screen
#SBATCH --account=nlpr3
#SBATCH --partition=cpu_short
#SBATCH --cpus-per-task=6
#SBATCH --mem=8G
#SBATCH --time=00:55:00
#SBATCH --output=.local/logs/ab2-tactics-screen-%j.log
set -eo pipefail
cd "$SLURM_SUBMIT_DIR"
module load python/3.14.0/gcc-15.1.0
source .venv/bin/activate
candidate="${1:?Specify forced, quiescence or ordering}"
checksums="${2:?Specify source checksum file}"
case "$candidate" in forced|quiescence|ordering) ;; *) echo "Invalid candidate: $candidate" >&2; exit 1 ;; esac
sha256sum -c "$checksums"
printf '%s  %s\n' \
 '77655b7f80f6e922b5375317ce139a37034e39015d27c357cb205ffff88345c9' 'agents/ab2_controle.py' \
 'ab3602b707ec8873c4aed80563b3c8fbf0a299043085c17d50adb671ab6535d0' 'agents/ab2_risk.py' \
 '0e907a6da12e24a82fcbc23fa633f18f1c4203615b1944233ddd8ddaf7943da5' 'agents/ab2_risk_tie.py' \
 '6c9cc58114b1f010aee506043747665c995497d2d767ddce594323d31920086c' 'agents/ab2_tie.py' \
 'bed8077a39f16561f0cc666a007d19cfe92f2251559f33dbc7076f3415637ac8' 'agents/ab_variants.py' | sha256sum -c -
python -B -m unittest tests.ab2_forced_win_cases tests.ab2_tactical_screen_cases tests.ab2_previous_move_cases
checkpoint=".local/campaigns/ab2-tactical-screen-${candidate}-20270201"
run_screen() {
  python -B scripts/ab2/screen_ab2_tactics.py --candidate "$candidate" --checkpoint "$checkpoint" --workers 6 "$@"
}
echo 'Starting with four games; any recorded fault or timeout stops the screen.'
run_screen --max-games 4
echo 'Continuing the checkpointed screen.'
run_screen
cat "$checkpoint/breakdown.md"
cat "$checkpoint/tactical-diagnostics.json"
