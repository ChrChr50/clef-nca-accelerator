"""Logical-time ARM/FPGA boundary. One tick is one native CartPole step."""
import argparse
from collections import deque
import hashlib
import json
from pathlib import Path

import numpy as np

from model_export.cartpole.accepted_arithmetic import accepted_format
from model_export.cartpole.fixed_deployment import FixedControllerPort
from model_export.cartpole.fixed_point import FixedNCA
from reference.original_nca.cartpole import CartPole
from reference.original_nca.core import load_tfjs_weights, seeded_initial_grid
from sw.cartpole.qualification import draws_for_action


def simulate(plant, decide, policy, delay, limit, capacity=4):
    """Atomic samples, nonpreemptive service, sample before dispatch at ties."""
    if policy not in ("latest", "fifo") or delay < 0 or limit < 1 or capacity < 1:
        raise ValueError("invalid policy, delay, limit or FIFO capacity")
    pending = deque()
    flight = None
    held_action, applied_seq = 0, None
    events = []
    for tick in range(limit):
        obs = plant.state.astype(np.float32)
        row = dict(tick=tick, sample_seq=tick, observation=obs.tolist())
        if flight and flight[0] == tick:
            _, applied_seq, held_action = flight
            row["published_seq"] = applied_seq
            flight = None
        if policy == "latest" and pending:
            row["overwritten_seq"] = pending.pop()[0]
        if len(pending) < capacity:
            pending.append((tick, obs))
        else:
            row["rejected_seq"] = tick
        if flight is None:
            seq, observation = pending.popleft()
            decision = decide(observation)
            if decision.action not in (0, 1):
                raise ValueError("invalid action")
            row.update(consumed_seq=seq, decision=decision.action,
                       grid_hash=decision.state_sha256, ready_tick=tick + delay)
            if delay:
                flight = (tick + delay, seq, decision.action)
            else:
                held_action, applied_seq = decision.action, seq
                row["published_seq"] = seq
        _, _, terminal = plant.step(held_action)
        row.update(applied_seq=applied_seq, action=held_action, terminal=terminal)
        events.append(row)
        if terminal:
            break
    return events


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model_dir", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--seeds", type=int, nargs="+", default=[10, 12])
    parser.add_argument("--delays", type=int, nargs="+", default=[0, 1, 3])
    parser.add_argument("--ticks", type=int, default=40)
    args = parser.parse_args()
    binary = args.model_dir / "group1-shard1of1.bin"
    digest = hashlib.sha256(binary.read_bytes()).hexdigest()
    freeze = json.loads(Path(__file__).with_name("deployment.freeze.v1.json").read_text())
    if digest != freeze["weights"]["blob_sha256"]:
        raise ValueError("model2 checkpoint identity mismatch")
    weights = load_tfjs_weights(args.model_dir / "model.json", binary)
    fmt = accepted_format()
    runs = []
    for seed in args.seeds:
        for delay in args.delays:
            for policy in ("fifo", "latest"):
                rng = np.random.RandomState(seed)
                plant = CartPole.reset(rng)
                controller = FixedControllerPort(FixedNCA(weights, fmt), seeded_initial_grid(seed ^ 0x5A17))
                def decide(obs):
                    _, masks = draws_for_action(rng)
                    return controller.decide(obs, masks)
                events = simulate(plant, decide, policy, delay, args.ticks)
                runs.append(dict(seed=seed, delay_ticks=delay, policy=policy, events=events))
    args.output.write_text(json.dumps(dict(model_sha256=digest, arithmetic=fmt.name,
        tick_seconds=plant.tau, horizon_ticks=args.ticks, runs=runs), separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
