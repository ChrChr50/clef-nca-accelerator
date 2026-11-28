"""Paired closed-loop threshold experiment. Run as a module from the repository root."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
from pathlib import Path

from experiments.two_region.closed_loop import (ROOT, FixedNCA, accepted_format,
    episode, load_tfjs_weights)

SEEDS = (100, 101, 102, 103)
HORIZON = 150
THRESHOLD = 0.05


def trial(args):
    seed, directory, expected = args
    blob = directory / "group1-shard1of1.bin"
    if hashlib.sha256(blob.read_bytes()).hexdigest() != expected:
        raise ValueError("wrong checkpoint")
    weights = load_tfjs_weights(directory / "model.json", blob)
    fmt = accepted_format()
    def run(policy, **options):
        return episode(seed, policy, FixedNCA(weights, fmt), HORIZON, **options)
    base = run("local")
    gated = run("local", threshold=THRESHOLD, record_slots=True)
    slots = gated["service_slots"]
    fixed = run("fixed_replay", service_pattern=slots, record_slots=True)
    if fixed["service_slots"] != [slots[i % len(slots)] for i in range(fixed["ticks"])]:
        raise AssertionError("fixed schedule received different service opportunities")
    # Spread the same grant count over the same period without reading plant state.
    n, k = len(slots), sum(slots)
    evenly = [((i+1)*k // n) != (i*k // n) for i in range(n)]
    periodic = run("fixed_replay", service_pattern=evenly, record_slots=True)
    if sum(evenly) != k:
        raise AssertionError("periodic budget mismatch")
    for row in (base, gated, fixed, periodic):
        if row["messages"] != row["updates"] or sum(row["grants"]) != row["updates"]:
            raise AssertionError("work accounting mismatch")
    return dict(seed=seed, ungated=base, gated=gated, fixed=fixed, periodic=periodic)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model_dir", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    digest = json.loads((ROOT / "sw/cartpole/deployment.freeze.v1.json").read_text())["weights"]["blob_sha256"]
    with ProcessPoolExecutor(max_workers=2) as pool:
        results = []
        for row in pool.map(trial, [(s, args.model_dir, digest) for s in SEEDS]):
            print(row["seed"], [(row[k]["ticks"], row[k]["updates"]) for k in
                  ("ungated", "gated", "fixed")], flush=True)
            results.append(row)
    args.output.write_text(json.dumps(dict(threshold=THRESHOLD, horizon_ticks=HORIZON,
        tick_ms=20, service_ticks=1, arithmetic="fidelity32", checkpoint_sha256=digest,
        runs=results), indent=2) + "\n")


if __name__ == "__main__":
    main()
