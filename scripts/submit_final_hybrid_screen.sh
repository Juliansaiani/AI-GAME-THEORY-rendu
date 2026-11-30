#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")/.."
module load python/3.14.0/gcc-15.1.0
source .venv/bin/activate
mkdir -p .local/logs .local/jobs
files=(agents/*.py scripts/mcts_v5/*.py scripts/mcts_v6/*.py
 scripts/ab2/ab2_forced_win.py scripts/ab2/ab2_mcts_hybrid.py scripts/ab2/screen_ab2_mcts_hybrid.py
 scripts/ab2/compare_v6_ab2_varied.py scripts/export_v6_examples.py scripts/screen_final_hybrid.py
 scripts/run_final_hybrid_screen.sbatch tests/hybrid_root_win_cases.py tests/ab2_forced_win_cases.py *.py)
for file in "${files[@]}"; do [[ -f "$file" ]] || { echo "Missing file: $file" >&2; exit 1; }; done
bash -n scripts/run_final_hybrid_screen.sbatch
python -B -m unittest tests.hybrid_root_win_cases tests.ab2_forced_win_cases
python -B -c 'from scripts.screen_final_hybrid import check_fresh_maps; check_fresh_maps(); print("Fresh-map check passed.")'
printf '%s  %s\n' \
 '77655b7f80f6e922b5375317ce139a37034e39015d27c357cb205ffff88345c9' 'agents/ab2_controle.py' \
 'ab3602b707ec8873c4aed80563b3c8fbf0a299043085c17d50adb671ab6535d0' 'agents/ab2_risk.py' \
 '0e907a6da12e24a82fcbc23fa633f18f1c4203615b1944233ddd8ddaf7943da5' 'agents/ab2_risk_tie.py' \
 '6c9cc58114b1f010aee506043747665c995497d2d767ddce594323d31920086c' 'agents/ab2_tie.py' \
 'bed8077a39f16561f0cc666a007d19cfe92f2251559f33dbc7076f3415637ac8' 'agents/ab_variants.py' | sha256sum -c -
checksums=$(mktemp .local/jobs/final-hybrid-sources-XXXXXXXX.sha256)
record=$(mktemp .local/jobs/final-hybrid-submitted-XXXXXXXX.txt)
sha256sum "${files[@]}" > "$checksums"
job=$(sbatch --parsable --array='0-2%2' scripts/run_final_hybrid_screen.sbatch "$checksums")
job=${job%%;*}
[[ "$job" =~ ^[0-9]+$ ]] || { echo "Unexpected job ID: $job" >&2; exit 1; }
echo "Submission record: $record"
echo "Source checksums: $checksums" | tee -a "$record"
echo "Array: $job (0 upgrade vs hybrid; 1 upgrade vs AB2; 2 hybrid vs AB2)" | tee -a "$record"
echo 'Each comparison uses 24 games across six matched maps; four games per map.' | tee -a "$record"
