#!/bin/bash
set -eo pipefail
mkdir -p .local/jobs .local/logs .local/datasets .local/models
for file in scripts/ab2/ab2_policy_features.py scripts/ab2/export_ab2_policy.py scripts/ab2/train_ab2_policy.py \
  scripts/ab2/ab2_policy_agent.py scripts/ab2/compare_ab2_policy.py scripts/ab2/compare_v6_ab2_varied.py \
  scripts/export_v6_examples.py scripts/train_v6_value.py scripts/ab2/run_ab2_policy_export.sbatch \
  scripts/ab2/run_ab2_policy_train.sbatch scripts/ab2/run_ab2_policy_eval.sbatch \
  .local/campaigns/v6-ab2-varied-20261220/manifest.json \
  .local/campaigns/v6-night-ab2-20261222/manifest.json; do
  [[ -f "$file" ]] || { echo "Missing required file: $file" >&2; exit 1; }
done
for file in scripts/ab2/run_ab2_policy_export.sbatch scripts/ab2/run_ab2_policy_train.sbatch scripts/ab2/run_ab2_policy_eval.sbatch; do bash -n "$file"; done
tracking=$(mktemp .local/jobs/ab2-policy-submitted-XXXXXXXX.txt)
checksums=$(mktemp .local/jobs/ab2-policy-sources-XXXXXXXX.sha256)
sha256sum scripts/ab2/ab2_policy_features.py scripts/ab2/export_ab2_policy.py scripts/ab2/train_ab2_policy.py \
  scripts/ab2/ab2_policy_agent.py scripts/ab2/compare_ab2_policy.py scripts/ab2/compare_v6_ab2_varied.py \
  scripts/export_v6_examples.py scripts/train_v6_value.py campaign.py game.py combat.py simulator.py \
  agents/ab2_controle.py agents/ab2_risk.py agents/ab2_risk_tie.py agents/ab2_tie.py agents/ab_variants.py > "$checksums"
echo "Submission record: $tracking"
echo "Source checksums: $checksums" | tee -a "$tracking"
data=$(sbatch --parsable scripts/ab2/run_ab2_policy_export.sbatch "$checksums")
data=${data%%;*}
[[ "$data" =~ ^[0-9]+$ ]] || { echo "Invalid data job ID: $data" >&2; exit 1; }
echo "CPU replay and export: $data" | tee -a "$tracking"
train=$(sbatch --parsable --dependency="afterok:${data}" scripts/ab2/run_ab2_policy_train.sbatch "$data" "$checksums")
train=${train%%;*}
[[ "$train" =~ ^[0-9]+$ ]] || { echo "Invalid GPU job ID: $train" >&2; exit 1; }
echo "GPU training: $train (after export)" | tee -a "$tracking"
for opponent in ab2 v6; do
  job=$(sbatch --parsable --dependency="afterok:${train}" scripts/ab2/run_ab2_policy_eval.sbatch "$train" "$opponent" "$checksums")
  job=${job%%;*}
  [[ "$job" =~ ^[0-9]+$ ]] || { echo "Invalid evaluation job ID: $job" >&2; exit 1; }
  echo "Neural AB2 vs $opponent: $job (after training)" | tee -a "$tracking"
done
echo "Expected model: .local/models/ab2-policy-${train}.json" | tee -a "$tracking"
