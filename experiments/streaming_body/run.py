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


class Controller:
    """The engineered streaming comparators and their persistent state."""

    def __init__(self, seed, model, mode):
        self.mode = mode
        self.model = model
        self.grid = None if mode == "reflex" else model.initial_grid(
            seeded_initial_grid(seed ^ 0x5A17))
        self.rng = np.random.RandomState(seed)
        CartPole.reset(self.rng)  # Preserve the historical mask sequence.
        self.observer = Observer()
        self.epochs = 0

    def demand(self, frame, *, extrapolate=False):
        if extrapolate:
            last_time, position = self.observer.previous
            rates = self.observer.rates
            predicted = position + (frame.time-last_time)*rates
            state = np.array([predicted[0], rates[0], predicted[1], rates[1]], np.float32)
        else:
            state = self.observer.update(frame)
        x, v, angle, spin = state
        neural = 0.
        if self.mode != "reflex":
            for _ in range(8 if self.mode == "nca8" else 1):
                mask = self.rng.random_sample((1,32,32,1)) <= .5
                self.grid = self.model.step(self.grid, state[None, :], mask)
                self.epochs += 1
            left, right = self.model.readout(self.grid)[0]
            neural = LIMIT * math.tanh(float(right-left)/(1 << self.model.fmt.state_fraction))
        reflex = 2*x + 3*v + 55*(angle+.02*spin) + 10*spin - .03*frame.felt_force
        demand = neural if self.mode in ("nca", "nca8") else reflex
        if self.mode == "hybrid":
            demand += .15*neural
        return 0. if abs(demand)<.12 else float(np.clip(demand,-LIMIT,LIMIT))


class Actuator:
    """Comparator motor model with transport lag and a finite force slew."""

    def __init__(self, latency_ticks=1):
        if latency_ticks < 1:
            raise ValueError("command latency must be at least one tick")
        self.commands = deque([0.] * latency_ticks)
        self.force = 0.

    def advance(self, target):
        self.commands.append(target)
        self.force += float(np.clip(self.commands.popleft()-self.force, -1., 1.))
        return self.force


def episode(seed, model, mode, seconds=3, *, visual_gap=False, latency_ticks=1):
    rng = np.random.RandomState(seed)
    plant = CartPole.reset(rng)
    plant.tau = DT
    controller = Controller(seed, model, mode)
    actuator = Actuator(latency_ticks)
    force = impulse = 0.
    releases = 0
    for tick in range(round(seconds/DT)):
        frame = observe(plant, tick, force)
        command = controller.demand(frame, extrapolate=visual_gap and 0.5 <= frame.time < 0.55)
        force = actuator.advance(command)
        releases += int(command == 0.)
        impulse += abs(force)*DT
        plant.force_mag = abs(force)
        _, _, fell = plant.step(int(force >= 0))
        if fell:
            break
    return dict(seed=seed, mode=mode, ticks=tick+1, seconds=(tick+1)*DT,
                fell=fell, epochs=controller.epochs, absolute_impulse=impulse, release_commands=releases)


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
