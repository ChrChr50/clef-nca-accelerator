"""Streaming, position-only CartPole with an idealized visual and force sensor."""
import argparse
import hashlib
import json
import math
from collections import deque
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from experiments.two_region.closed_loop import (ROOT, CartPole, FixedNCA, accepted_format,
    load_tfjs_weights, seeded_initial_grid)

DT = .005
LIMIT = 10.


@dataclass(frozen=True)
class Frame:
    time: float
    pivot_pixel: int
    tip_offset_pixel: int
    felt_force: float


def observe(plant, tick, force):
    # Orthographic side view, 1000 pixels/metre, 1 m visible pole.
    return Frame(tick*DT, round(1000*plant.state[0]),
                 round(1000*math.sin(plant.state[2])), round(force*10)/10)


class Observer:
    def __init__(self):
        self.previous = None
        self.rates = np.zeros(2)

    def update(self, frame):
        position = np.array([frame.pivot_pixel/1000,
                             math.asin(frame.tip_offset_pixel/1000)])
        if self.previous is not None:
            t, old = self.previous
            self.rates = .65*self.rates + .35*(position-old)/(frame.time-t)
        self.previous = frame.time, position
        return np.array([position[0], self.rates[0], position[1], self.rates[1]], np.float32)


def episode(seed, model, mode, seconds=3, *, visual_gap=False, latency_ticks=1):
    rng = np.random.RandomState(seed)
    plant = CartPole.reset(rng)
    plant.tau = DT
    grid = model.initial_grid(seeded_initial_grid(seed ^ 0x5A17))
    observer = Observer()
    if latency_ticks < 1:
        raise ValueError("command latency must be at least one tick")
    commands = deque([0.] * latency_ticks)
    force = impulse = 0.
    epochs = releases = 0
    for tick in range(round(seconds/DT)):
        frame = observe(plant, tick, force)
        if visual_gap and 0.5 <= frame.time < 0.55:
            # Constant-velocity propagation from the last visible landmarks.
            last_time, position = observer.previous
            predicted = position + (frame.time-last_time)*observer.rates
            state = np.array([predicted[0],observer.rates[0],predicted[1],observer.rates[1]], np.float32)
        else:
            state = observer.update(frame)
        x, v, angle, spin = state
        neural = 0.
        if mode != "reflex":
            inputs = state[None, :]
            for _ in range(8 if mode == "nca8" else 1):
                mask = rng.random_sample((1,32,32,1)) <= .5
                grid = model.step(grid, inputs, mask)
                epochs += 1
            left, right = model.readout(grid)[0]
            neural = LIMIT * math.tanh(float(right-left)/(1 << model.fmt.state_fraction))
        # Explicit engineered feedback comparator; hybrid grants NCA limited authority.
        reflex = 2*x + 3*v + 55*(angle+.02*spin) + 10*spin - .03*frame.felt_force
        demand = neural if mode in ("nca", "nca8") else reflex
        if mode == "hybrid":
            demand += .15*neural
        command = 0. if abs(demand)<.12 else float(np.clip(demand,-LIMIT,LIMIT))
        # Previous command reaches muscle this tick. Slew-limited physical force.
        commands.append(command)
        force += float(np.clip(commands.popleft()-force, -1., 1.))
        releases += int(command == 0.)
        impulse += abs(force)*DT
        plant.force_mag = abs(force)
        _, _, fell = plant.step(int(force >= 0))
        if fell:
            break
    return dict(seed=seed, mode=mode, ticks=tick+1, seconds=(tick+1)*DT,
                fell=fell, epochs=epochs, absolute_impulse=impulse, release_commands=releases)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model_dir",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--probes", action="store_true")
    args=parser.parse_args()
    blob=args.model_dir/"group1-shard1of1.bin"
    freeze=json.loads((ROOT/"sw/cartpole/deployment.freeze.v1.json").read_text())
    digest=hashlib.sha256(blob.read_bytes()).hexdigest()
    if digest!=freeze["weights"]["blob_sha256"]:
        raise ValueError("checkpoint mismatch")
    weights=load_tfjs_weights(args.model_dir/"model.json",blob)
    if args.probes:
        probes = [dict(gap=gap, delay_ticks=delay,
                       **episode(10, FixedNCA(weights, fmt), "nca8",
                                 visual_gap=gap, latency_ticks=delay))
                  for gap, delay in [(True, 1), (False, 4), (True, 4)]]
        args.output.write_text(json.dumps(probes, indent=2) + "\n")
        return
    rows=[]
    for seed in range(10,16):
        for mode in ("reflex","nca","nca8","hybrid"):
            row=episode(seed,FixedNCA(weights,accepted_format()),mode)
            rows.append(row)
            print(seed,mode,row["seconds"],flush=True)
    args.output.write_text(json.dumps(dict(checkpoint_sha256=digest,runs=rows),indent=2)+"\n")


if __name__=="__main__":
    main()
