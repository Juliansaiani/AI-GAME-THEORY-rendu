#!/bin/bash
#SBATCH --job-name=ab2-deadlock-screen
#SBATCH --account=nlpr3
#SBATCH --partition=cpu_short
#SBATCH --cpus-per-task=6
#SBATCH --mem=8G
#SBATCH --time=00:55:00
#SBATCH --output=.local/logs/ab2-deadlock-screen-%j.log
set -eo pipefail
cd "$SLURM_SUBMIT_DIR"
module load python/3.14.0/gcc-15.1.0
source .venv/bin/activate
condition="${1:?Specify escape-ab2, escape-v6 or control-v6}"
checksums="${2:?Specify source checksum file}"
case "$condition" in escape-ab2|escape-v6|control-v6) ;; *) echo "Invalid condition: $condition" >&2; exit 1 ;; esac
sha256sum -c "$checksums"
printf '%s  %s\n' \
 '77655b7f80f6e922b5375317ce139a37034e39015d27c357cb205ffff88345c9' 'agents/ab2_controle.py' \
 'ab3602b707ec8873c4aed80563b3c8fbf0a299043085c17d50adb671ab6535d0' 'agents/ab2_risk.py' \
 '0e907a6da12e24a82fcbc23fa633f18f1c4203615b1944233ddd8ddaf7943da5' 'agents/ab2_risk_tie.py' \
 '6c9cc58114b1f010aee506043747665c995497d2d767ddce594323d31920086c' 'agents/ab2_tie.py' \
 'bed8077a39f16561f0cc666a007d19cfe92f2251559f33dbc7076f3415637ac8' 'agents/ab_variants.py' | sha256sum -c -
python -B -m unittest tests.ab2_deadlock_cases
checkpoint=".local/campaigns/ab2-deadlock-screen-${condition}-20270211"
run_screen() {
  python -B scripts/ab2/screen_ab2_deadlock.py --condition "$condition" --checkpoint "$checkpoint" --workers 6 "$@"
}
echo 'Starting with four games; any recorded fault or timeout stops the screen.'
run_screen --max-games 4
echo 'Continuing the checkpointed screen.'
run_screen
cat "$checkpoint/breakdown.md"
cat "$checkpoint/deadlock-diagnostics.json"
