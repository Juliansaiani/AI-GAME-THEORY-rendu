"""Extract experiment reports and verify their checksums."""
import hashlib
import json
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
REPORT_LABELS = {'overnight-round-robin-20270301': 'all-pairs-tournament', 'ab2-width-overnight-20270331': 'width-comparison', 'ab2-mcts-time-control-20270501': 'hybrid-time-control'}
data = json.loads((ROOT / 'results/comparison-data.json').read_text(encoding='utf-8'))
paths = {item.get('source_member', item['source_path']) for group in ('mcts_comparisons', 'round_robin_pairs')
         for item in data[group]}
archives = [ROOT / 'results/archives/mcts.zip', ROOT / 'results/archives/supercomputer-centrale.zip']
with ZipFile(archives[1]) as z:
    paths.update(name for name in z.namelist()
                 if name.startswith('experiments/supercomputer-centrale/reports/')
                 and name.endswith('.md'))
copied = 0
for name in sorted(paths):
    member = PurePosixPath(name)
    if member.is_absolute() or '..' in member.parts or member.suffix != '.md':
        raise ValueError(f'Unexpected report path: {name}')
    matches = []
    for archive in archives:
        with ZipFile(archive) as z:
            if name in z.namelist():
                matches.append(z.read(name))
    if len(matches) != 1:
        raise ValueError(f'Expected one source for {name}, found {len(matches)}')
    local_name = name
    for original, label in REPORT_LABELS.items():
        local_name = local_name.replace('/' + original + '/', '/' + label + '/')
    target = ROOT.joinpath(*PurePosixPath(local_name).parts)
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists() and target.read_bytes() != matches[0]:
        raise ValueError(f'Existing report differs: {name}')
    target.write_bytes(matches[0])
    assert hashlib.sha256(target.read_bytes()).digest() == hashlib.sha256(matches[0]).digest()
    copied += 1
print(f'Verified {copied} comparison reports against their archive members.')
