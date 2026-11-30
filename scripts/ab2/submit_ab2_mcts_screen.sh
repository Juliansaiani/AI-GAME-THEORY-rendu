#!/bin/bash
set -eo pipefail
mkdir -p .local/logs .local/jobs
for file in scripts/ab2/ab2_mcts_hybrid.py scripts/ab2/screen_ab2_mcts_hybrid.py tests/ab2_mcts_hybrid_cases.py \
  scripts/ab2/compare_v6_ab2_varied.py scripts/export_v6_examples.py scripts/ab2/run_ab2_mcts_screen.sbatch; do
  [[ -f "$file" ]] || { echo "Missing required file: $file" >&2; exit 1; }
done
bash -n scripts/ab2/run_ab2_mcts_screen.sbatch
tracking=$(mktemp .local/jobs/ab2-mcts-screen-submitted-XXXXXXXX.txt)
checksums=$(mktemp .local/jobs/ab2-mcts-screen-sources-XXXXXXXX.sha256)
sha256sum scripts/ab2/ab2_mcts_hybrid.py scripts/ab2/screen_ab2_mcts_hybrid.py tests/ab2_mcts_hybrid_cases.py \
  scripts/ab2/compare_v6_ab2_varied.py scripts/export_v6_examples.py campaign.py candidates.py game.py combat.py simulator.py search.py \
  strategy.py evaluation.py macro.py agents/builtin.py agents/mcts_memory.py \
  scripts/mcts_v5/__init__.py scripts/mcts_v5/agent.py scripts/mcts_v5/value.py \
  scripts/mcts_v6/__init__.py scripts/mcts_v6/agent.py scripts/mcts_v6/value.py > "$checksums"
echo "Submission record: $tracking"
echo "Source checksums: $checksums" | tee -a "$tracking"
for condition in hybrid-ab2 hybrid-v6 control-v6; do
  job=$(sbatch --parsable scripts/ab2/run_ab2_mcts_screen.sbatch "$condition" "$checksums")
  job=${job%%;*}
  [[ "$job" =~ ^[0-9]+$ ]] || { echo "Invalid job ID: $job" >&2; exit 1; }
  echo "$condition: $job" | tee -a "$tracking"
done
