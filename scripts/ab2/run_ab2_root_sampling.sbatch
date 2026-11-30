#!/bin/bash
#SBATCH --job-name=ab2-root-sampling
#SBATCH --account=nlpr3
#SBATCH --partition=cpu_med
#SBATCH --cpus-per-task=6
#SBATCH --mem=8G
#SBATCH --time=03:45:00
#SBATCH --output=.local/logs/ab2-root-sampling-%j.log

set -eo pipefail
cd "$SLURM_SUBMIT_DIR"
module load python/3.14.0/gcc-15.1.0
source .venv/bin/activate
opponent="${1:?Specify ab2 or v6}"
case "$opponent" in ab2|v6) ;; *) echo "Invalid opponent: $opponent" >&2; exit 1 ;; esac
printf '%s  %s\n' \
 '84e72b48fc1e265172add1bbafdc4dd6619b0553206c6e517a095564dcba4a2b' 'scripts/ab2/ab2_root_sampling.py' \
 '7870c355418247a7ffcb1cecaf926658dae29c42e4363623b09380a260cd6b69' 'scripts/ab2/compare_ab2_root_sampling.py' \
 '77655b7f80f6e922b5375317ce139a37034e39015d27c357cb205ffff88345c9' 'agents/ab2_controle.py' \
 'ab3602b707ec8873c4aed80563b3c8fbf0a299043085c17d50adb671ab6535d0' 'agents/ab2_risk.py' \
 '0e907a6da12e24a82fcbc23fa633f18f1c4203615b1944233ddd8ddaf7943da5' 'agents/ab2_risk_tie.py' \
 '6c9cc58114b1f010aee506043747665c995497d2d767ddce594323d31920086c' 'agents/ab2_tie.py' \
 'bed8077a39f16561f0cc666a007d19cfe92f2251559f33dbc7076f3415637ac8' 'agents/ab_variants.py' | sha256sum -c -

checkpoint=".local/campaigns/ab2-root-sampling-${opponent}-20270107"
run_comparison() {
  python -B scripts/ab2/compare_ab2_root_sampling.py --checkpoint "$checkpoint" \
    --opponent "$opponent" --samples 8 --workers 6 \
    --model models/v6-value-night-2784267.json "$@"
}
echo 'Starting four games; any recorded fault or timeout stops the run.'
run_comparison --max-games 4
echo 'Continuing the checkpointed comparison.'
run_comparison
cat "$checkpoint/breakdown.md"
cat "$checkpoint/sampling-diagnostics.json"
