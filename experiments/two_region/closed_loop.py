"""Closed-loop two-region observation front end and the frozen fidelity32 controller."""
import argparse
import hashlib
import json
from pathlib import Path
import random
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
if sys.path[0] == str(Path(__file__).resolve().parent):
    sys.path.pop(0)  # sibling reference.py would shadow the reference namespace
sys.path.insert(0, str(ROOT))
from experiments.two_region.reference import Regions
from sw.cartpole.continuous import (CartPole, FixedControllerPort, FixedNCA,
    accepted_format, draws_for_action, load_tfjs_weights, seeded_initial_grid)


def episode(seed, policy, model, horizon, *, threshold=0.0, service_pattern=None, record_slots=False):
    rng = np.random.RandomState(seed)
    plant = CartPole.reset(rng)
    controller = FixedControllerPort(model, seeded_initial_grid(seed ^ 0x5A17))
    regions = Regions(threshold)
    slots = []
    order = [tick % 2 for tick in range(horizon)]
    random.Random(seed ^ 0x5EB).shuffle(order)
    held = 0
    grants = [0, 0]
    sensory_scores = 0
    applied = bytearray()
    for tick in range(horizon):
        obs = plant.state.astype(np.float32)
        if policy != "raw":
            sample = (float(obs[0])/plant.x_threshold, float(obs[2])/plant.theta_threshold)
            if policy == "local":
                plan = None
            elif policy == "dense":
                plan = (0, 1)
            elif policy == "fixed":
                plan = (tick % 2,)
            elif policy == "fixed_replay":
                eligible = service_pattern[tick % len(service_pattern)]
                plan = (regions.updates % 2,) if eligible else ()
            elif policy == "shuffled":
                plan = (order[tick],)
            elif policy == "input_only":
                sensory_scores += 2
                index = tick % 2 if abs(sample[0]) == abs(sample[1]) else int(abs(sample[1]) > abs(sample[0]))
                plan = (index,)
            else:
                raise ValueError(policy)
            selected = regions.step(sample, tick, plan)
            if record_slots:
                slots.append(bool(selected))
            for i in selected:
                grants[i] += 1
            obs[0] = regions.state[0] * plant.x_threshold
            obs[2] = regions.state[1] * plant.theta_threshold
        _, masks = draws_for_action(rng)
        decision = controller.decide(obs, masks)
        applied.append(held)
        _, _, fell = plant.step(held)
        held = decision.action
        if fell:
            break
    return dict(**({"service_slots": slots} if record_slots else {}),
                seed=seed, policy=policy, ticks=len(applied), fell=fell,
                applied_sha256=hashlib.sha256(applied).hexdigest(), grants=grants,
                request_evaluations=regions.request_evaluations, requests=regions.requests,
                input_scores=sensory_scores, updates=regions.updates, messages=regions.messages)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model_dir", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    blob = args.model_dir / "group1-shard1of1.bin"
    digest = hashlib.sha256(blob.read_bytes()).hexdigest()
    freeze = json.loads((ROOT / "sw/cartpole/deployment.freeze.v1.json").read_text())
    if digest != freeze["weights"]["blob_sha256"]:
        raise ValueError("unexpected checkpoint")
    weights = load_tfjs_weights(args.model_dir / "model.json", blob)
    fmt = accepted_format()
    runs = []
    horizon = 60
    for seed in range(10, 16):
        for policy in ("raw", "dense", "fixed", "shuffled", "input_only", "local"):
            row = episode(seed, policy, FixedNCA(weights, fmt), horizon)
            runs.append(row)
            print(seed, policy, row["ticks"], flush=True)
    args.output.write_text(json.dumps(dict(model_sha256=digest, horizon_ticks=horizon,
        service_ticks=1, tick_ms=20, runs=runs), indent=2) + "\n")


if __name__ == "__main__":
    main()
