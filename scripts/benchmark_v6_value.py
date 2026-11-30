"""Benchmark experimental V6 value-model CPU inference; does not alter an agent.

This intentionally imports no AI library. Times include map feature extraction,
normalization, neural layers and softmax, with the weights already loaded.
"""

import argparse
from collections import defaultdict
from hashlib import sha256
import json
import math
from pathlib import Path
import random
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))
from scripts.train_v6_value import FEATURE_VERSION, family, features


class ValueModel:
    def __init__(self, payload):
        if (payload.get("schema_version") != 1 or payload.get("feature_version") != FEATURE_VERSION
                or payload.get("classes") != [-1, 0, 1] or payload.get("activation") != "relu"):
            raise ValueError("Unsupported value-model format or feature schema.")
        trainer = ROOT / "scripts/train_v6_value.py"
        if payload.get("trainer_sha256") != sha256(trainer.read_bytes()).hexdigest():
            raise ValueError("Trainer/feature source differs from the model; do not benchmark mismatched features.")
        self.shape = payload["architecture"]
        if (len(self.shape) != 4 or self.shape[0] != payload["feature_count"]
                or self.shape[1:] != [32, 16, 3]):
            raise ValueError("Unsupported neural architecture.")
        self.mean = payload["normalization"]["mean"]
        self.scale = payload["normalization"]["scale"]
        if (len(self.mean) != self.shape[0] or len(self.scale) != self.shape[0]
                or not all(math.isfinite(x) for x in self.mean + self.scale)
                or not all(x > 0 for x in self.scale)):
            raise ValueError("Invalid model normalization.")
        params = payload["parameters"]
        self.layers = []
        for layer, ni, no in zip((0, 2, 4), self.shape, self.shape[1:]):
            weights, biases = params[f"{layer}.weight"], params[f"{layer}.bias"]
            if (len(weights) != no or len(biases) != no or any(len(row) != ni for row in weights)
                    or not all(math.isfinite(x) for row in weights for x in row)
                    or not all(math.isfinite(x) for x in biases)):
                raise ValueError("Invalid neural layer dimensions or weights.")
            self.layers.append((weights, biases))

    def predict(self, state, max_plies):
        vector = features(state, max_plies)
        if len(vector) != self.shape[0]:
            raise ValueError("Feature dimension differs from the model.")
        vector = [(x - mean) / scale for x, mean, scale in zip(vector, self.mean, self.scale)]
        for index, (weights, biases) in enumerate(self.layers):
            vector = [bias + sum(weight * x for weight, x in zip(row, vector))
                      for row, bias in zip(weights, biases)]
            if index < len(self.layers) - 1:
                vector = [max(0.0, value) for value in vector]
        if not all(math.isfinite(value) for value in vector):
            raise ValueError("The model returned non-finite scores.")
        exponentials = [math.exp(value - max(vector)) for value in vector]
        total = sum(exponentials)
        return [x / total for x in exponentials]  # loss, draw, win


def reservoir(paths, limit, seed):
    rng = random.Random(seed)
    selected, seen = defaultdict(list), defaultdict(int)
    for path in paths:
        with Path(path).open(encoding="utf-8") as stream:
            for line in stream:
                if not line.strip():
                    continue
                row = json.loads(line)
                group = family(row["map_name"])
                seen[group] += 1
                item = (row["state"], row["settings"]["max_plies"])
                if len(selected[group]) < limit:
                    selected[group].append(item)
                else:
                    replace = rng.randrange(seen[group])
                    if replace < limit:
                        selected[group][replace] = item
    if not selected:
        raise ValueError("No positions found in the datasets.")
    return dict(selected), dict(seen)


def benchmark(model, samples):
    summary = {}
    for name, positions in sorted(samples.items()):
        durations = []
        for state, max_plies in positions:
            start = time.perf_counter_ns()
            probabilities = model.predict(state, max_plies)
            elapsed_ms = (time.perf_counter_ns() - start) / 1_000_000
            if abs(sum(probabilities) - 1) > 1e-9:
                raise ValueError("Model probabilities are not normalized.")
            durations.append(elapsed_ms)
        durations.sort()
        summary[name] = {"count": len(durations), "p50_ms": durations[(len(durations) - 1) // 2],
                         "p95_ms": durations[math.ceil(len(durations) * 0.95) - 1],
                         "max_ms": durations[-1]}
    return summary


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--data", nargs="+", type=Path, required=True)
    parser.add_argument("--samples-per-family", type=int, default=64)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args(argv)
    try:
        if args.samples_per_family < 1:
            raise ValueError("Sample count must be positive.")
        payload = json.loads(args.model.read_text(encoding="utf-8"))
        model = ValueModel(payload)
        samples, available = reservoir(args.data, args.samples_per_family, args.seed)
        # One warm-up call; all timed calls still include feature extraction.
        state, cap = next(iter(samples.values()))[0]
        model.predict(state, cap)
        results = benchmark(model, samples)
        print("Model:", args.model)
        print("Available positions by size:", json.dumps(available, sort_keys=True))
        print("Milliseconds per decision evaluation (features + network + softmax):")
        for name, row in results.items():
            print(f"  {name}: {row['count']} samples | median {row['p50_ms']:.3f} ms"
                  f" | p95 {row['p95_ms']:.3f} ms | max {row['max_ms']:.3f} ms")
        print("CPU timing only; excludes game search, move generation and network/model loading.")
        print("These are sampled timings, not a deadline guarantee or evidence of a stronger bot.")
    except (OSError, ValueError, KeyError, TypeError, OverflowError) as error:
        parser.exit(1, f"Benchmark failed: {error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
