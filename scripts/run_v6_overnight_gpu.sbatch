#!/bin/bash
#SBATCH --job-name=v6-train-night
#SBATCH --account=nlpr3
#SBATCH --partition=gpu_test
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=2
#SBATCH --mem=8G
#SBATCH --time=00:50:00
#SBATCH --output=.local/logs/v6-train-night-%j.log

set -eo pipefail
cd "$SLURM_SUBMIT_DIR"
module load python/3.14.0/gcc-15.1.0
source .venv/bin/activate
ab2_job="${1:?Specify AB2 data job ID}"
v5_job="${2:?Specify V5 data job ID}"
ab2_data=".local/datasets/v6-night-ab2-${ab2_job}.jsonl"
v5_data=".local/datasets/v6-night-v5-${v5_job}.jsonl"
printf '%s  %s\n' \
  'bb401f62a42856fcb066e8274e856eb5ec03a529749d89bc663829cd5c9d91cb' 'scripts/train_v6_value.py' | sha256sum -c -

python - "$ab2_data" "$v5_data" <<'PY'
from hashlib import sha256
import json
from pathlib import Path
import sys
for kind, name in zip(("ab2", "v5"), sys.argv[1:]):
    path = Path(name)
    meta = json.loads(Path(name + ".metadata.json").read_text(encoding="utf-8"))
    if meta["kind"] != kind or meta["games"] != 48 or meta["maps"] != 12 or meta["decisions"] < 1:
        raise SystemExit(f"Invalid completed dataset metadata: {name}")
    if sha256(path.read_bytes()).hexdigest() != meta["dataset_sha256"]:
        raise SystemExit(f"Dataset checksum mismatch: {name}")
print("Both 48-game datasets and checksums verified.", flush=True)
PY

python -B scripts/train_v6_value.py --device cuda \
  --data data/v6-training-20261127.jsonl \
         data/v6-diverse-controle-20261129.jsonl \
         data/v6-diverse-replies-20261129.jsonl \
         data/v6-diverse-v5-20261129.jsonl \
         "$ab2_data" "$v5_data" \
  --output ".local/models/v6-value-night-${SLURM_JOB_ID}.json"
