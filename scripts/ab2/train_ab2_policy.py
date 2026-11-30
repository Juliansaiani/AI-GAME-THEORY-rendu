"""Train a small GPU policy ranker to imitate original AB2's chosen actions."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))
from scripts.ab2.ab2_policy_features import FEATURE_COUNT, FEATURE_VERSION
from scripts.train_v6_value import family, split_maps


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--device', choices=('cpu', 'cuda'), default='cuda')
    parser.add_argument('--epochs', type=int, default=25)
    parser.add_argument('--batch-size', type=int, default=256)
    parser.add_argument('--seed', type=int, default=42)
    args = parser.parse_args()
    if args.output.exists():
        parser.error('Model already exists; refusing to overwrite.')
    if args.epochs < 1 or args.batch_size < 1:
        parser.error('Epoch and batch counts must be positive.')
    import torch
    import torch.nn.functional as F
    if args.device == 'cuda' and not torch.cuda.is_available():
        parser.error('CUDA unavailable; no CPU fallback.')
    torch.set_num_threads(2)
    torch.manual_seed(args.seed)
    if args.device == 'cuda':
        torch.cuda.manual_seed_all(args.seed)
    rows, by_map, seen = [], {}, set()
    with args.data.open(encoding='utf-8') as stream:
        for line in stream:
            item = json.loads(line)
            key = (item['game_id'], item['ply'])
            candidates = item['candidates']
            if (item['version'] != FEATURE_VERSION or key in seen or len(candidates) < 2 or
                    any(len(x) != FEATURE_COUNT for x in candidates) or
                    not 0 <= item['chosen'] < len(candidates)):
                raise ValueError('Invalid or duplicated training example.')
            seen.add(key)
            label = family(item['map_name'])
            if item['map_id'] in by_map and by_map[item['map_id']] != label:
                raise ValueError('Map has inconsistent size labels.')
            by_map[item['map_id']] = label
            rows.append(item)
    train_maps, valid_maps = split_maps(by_map, args.seed, .2)
    train = [r for r in rows if r['map_id'] in train_maps]
    valid = [r for r in rows if r['map_id'] in valid_maps]
    if not train or not valid:
        raise ValueError('Need non-empty map-separated train and validation sets.')
    width = max(len(r['candidates']) for r in rows)
    def tensors(items):
        x, mask = [], []
        for row in items:
            n = len(row['candidates'])
            x.append(row['candidates'] + [[0.0] * FEATURE_COUNT] * (width - n))
            mask.append([True] * n + [False] * (width - n))
        return (torch.tensor(x, dtype=torch.float32), torch.tensor(mask, dtype=torch.bool),
                torch.tensor([r['chosen'] for r in items], dtype=torch.long))
    tx, tm, ty = tensors(train)
    vx, vm, vy = tensors(valid)
    flat = tx[tm]
    means = flat.mean(dim=0)
    scales = flat.std(dim=0, unbiased=False).clamp(min=.01)
    device = torch.device(args.device)
    tx, tm, ty = ((tx-means)/scales).to(device), tm.to(device), ty.to(device)
    vx, vm, vy = ((vx-means)/scales).to(device), vm.to(device), vy.to(device)
    model = torch.nn.Sequential(torch.nn.Linear(FEATURE_COUNT, 32), torch.nn.ReLU(),
                                torch.nn.Linear(32, 1)).to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=.001)
    game_sizes = Counter(r['game_id'] for r in train)
    sampling = torch.tensor([1/game_sizes[r['game_id']] for r in train], dtype=torch.double)
    val_sizes = Counter(r['game_id'] for r in valid)
    weights = torch.tensor([1/val_sizes[r['game_id']] for r in valid], device=device)
    weights = weights / weights.sum()
    random_sampler = torch.Generator().manual_seed(args.seed)
    best_loss, best, best_epoch, stale = float('inf'), None, 0, 0
    print('Device:', device, flush=True)
    if device.type == 'cuda':
        print('GPU:', torch.cuda.get_device_name(0), flush=True)
    print(f'Training: {len(train)} positions, {len(game_sizes)} games, {len(train_maps)} exact maps.', flush=True)
    print(f'Validation: {len(valid)} positions, {len(val_sizes)} games, {len(valid_maps)} exact maps.', flush=True)
    print('Validation measures imitation of AB2, not wins or move quality.', flush=True)
    for epoch in range(1, args.epochs+1):
        model.train()
        indices = torch.multinomial(sampling, len(train), replacement=True, generator=random_sampler).to(device)
        for ids in indices.split(args.batch_size):
            scores = model(tx[ids]).squeeze(-1).masked_fill(~tm[ids], -1e9)
            loss = F.cross_entropy(scores, ty[ids])
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            optimizer.step()
        model.eval()
        with torch.no_grad():
            scores = model(vx).squeeze(-1).masked_fill(~vm, -1e9)
            losses = F.cross_entropy(scores, vy, reduction='none')
            value = (losses * weights).sum().item()
            accuracy = ((scores.argmax(dim=1) == vy).float() * weights).sum().item()
            baseline = ((vy == 0).float() * weights).sum().item()
        print(f'Epoch {epoch}: validation log-loss {value:.4f}; game-weighted top-1 {accuracy:.3f}; generator-first {baseline:.3f}', flush=True)
        if value < best_loss - 1e-5:
            best_loss, best_epoch, stale = value, epoch, 0
            best = {key: val.detach().cpu().clone() for key, val in model.state_dict().items()}
        else:
            stale += 1
            if stale >= 5:
                break
    payload = dict(schema_version=1, feature_version=FEATURE_VERSION, feature_count=FEATURE_COUNT,
                   architecture=[FEATURE_COUNT, 32, 1], means=means.tolist(), scales=scales.tolist(),
                   weights=[best['0.weight'].tolist(), best['2.weight'].tolist()],
                   biases=[best['0.bias'].tolist(), best['2.bias'].tolist()],
                   training_maps=sorted(train_maps), validation_maps=sorted(valid_maps),
                   training_games=len(game_sizes), validation_games=len(val_sizes),
                   dataset_sha256=sha256(args.data.read_bytes()).hexdigest(),
                   best_epoch=best_epoch, validation_log_loss=best_loss,
                   purpose='AB2 chosen-action imitation; not demonstrated game strength')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(payload, stream, allow_nan=False)
        stream.write('\n')
    print(f'Model saved: {args.output}; best validation epoch {best_epoch}.', flush=True)


if __name__ == '__main__':
    main()
