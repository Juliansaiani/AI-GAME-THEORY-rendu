#!/bin/bash
set -eo pipefail
mkdir -p .local/logs .local/jobs
for file in scripts/ab2/ab2_forced_win.py scripts/ab2/ab2_previous_move.py scripts/ab2/screen_ab2_tactics.py \
  tests/ab2_forced_win_cases.py tests/ab2_tactical_screen_cases.py tests/ab2_previous_move_cases.py \
  scripts/ab2/compare_v6_ab2_varied.py scripts/export_v6_examples.py scripts/ab2/run_ab2_tactical_screen.sbatch; do
  [[ -f "$file" ]] || { echo "Missing required file: $file" >&2; exit 1; }
done
bash -n scripts/ab2/run_ab2_tactical_screen.sbatch
tracking=$(mktemp .local/jobs/ab2-tactical-screen-submitted-XXXXXXXX.txt)
checksums=$(mktemp .local/jobs/ab2-tactical-screen-sources-XXXXXXXX.sha256)
sha256sum scripts/ab2/ab2_forced_win.py scripts/ab2/ab2_previous_move.py scripts/ab2/screen_ab2_tactics.py \
  tests/ab2_forced_win_cases.py tests/ab2_tactical_screen_cases.py tests/ab2_previous_move_cases.py \
  scripts/ab2/compare_v6_ab2_varied.py scripts/export_v6_examples.py campaign.py candidates.py game.py combat.py simulator.py > "$checksums"
echo "Submission record: $tracking"
echo "Source checksums: $checksums" | tee -a "$tracking"
for candidate in forced quiescence ordering; do
  job=$(sbatch --parsable scripts/ab2/run_ab2_tactical_screen.sbatch "$candidate" "$checksums")
  job=${job%%;*}
  [[ "$job" =~ ^[0-9]+$ ]] || { echo "Invalid job ID: $job" >&2; exit 1; }
  echo "$candidate vs original AB2: $job" | tee -a "$tracking"
done
