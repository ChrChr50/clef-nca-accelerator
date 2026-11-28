"""Two-stream CartPole reference and observer-side assay calibration."""

import argparse
from copy import deepcopy
from dataclasses import dataclass
import hashlib
import json
import math
from pathlib import Path

import numpy as np

from experiments.streaming_body.run import Actuator, Controller, DT, Frame, LIMIT, observe
from sw.cartpole.continuous import (CartPole, FixedNCA, accepted_format,
                                   load_tfjs_weights)

HORIZON = 600
SEEDS = range(10, 16)


@dataclass(frozen=True)
class Sensation:
    """A sample of the idealized side view, timestamped at acquisition."""

    time: float
    pivot_pixel: int
    tip_offset_pixel: int


class World:
    def __init__(self, seed):
        self.plant = CartPole.reset(np.random.RandomState(seed))
        self.plant.tau = DT
        self.tick = 0

    def sense(self):
        frame = observe(self.plant, self.tick, 0.)
        return Sensation(frame.time, frame.pivot_pixel, frame.tip_offset_pixel)

    def advance(self, force):
        if not math.isfinite(force) or abs(force) > LIMIT:
            raise ValueError("applied force outside the motor envelope")
        self.plant.force_mag = abs(force)
        self.plant.step(int(force >= 0))
        self.tick += 1

    def outside_balance_envelope(self):
        x, _, angle, _ = self.plant.state
        return abs(x) > self.plant.x_threshold or abs(angle) > self.plant.theta_threshold


class Comparator:
    """Designer-supplied reference behind the same ports as the future patch."""

    def __init__(self, seed, mode, model=None):
        self.control = Controller(seed, model, mode)
        self.motor = Actuator()
        self.releases = 0

    def exchange(self, sample):
        # It can feel its own motor state. The world supplies only sight.
        frame = Frame(sample.time, sample.pivot_pixel, sample.tip_offset_pixel,
                      round(self.motor.force*10)/10)
        target = self.control.demand(frame)
        self.releases += int(target == 0.)
        return self.motor.advance(target)


def expose(seed, mode, model=None, *, condition="live", donor=()):
    world = World(seed)
    patch = Comparator(seed, mode, model)
    first_exit = None
    impulse = 0.
    senses = []
    early = None
    for tick in range(HORIZON):
        actual = world.sense()
        senses.append(actual)
        sample = actual
        if condition == "blind":
            sample = Sensation(actual.time, 0, 0)
        if condition == "yoked":
            sample = donor[tick]
        force = 0. if condition == "quiet" else patch.exchange(sample)
        applied = 0. if condition in ("disconnected", "yoked") else force
        world.advance(applied)
        impulse += abs(applied)*DT
        if early is None and (world.outside_balance_envelope() or world.tick == HORIZON):
            first_exit = world.tick if world.outside_balance_envelope() else None
            early = dict(seed=seed, mode=mode, ticks=world.tick, seconds=world.tick*DT,
                         fell=first_exit is not None, epochs=patch.control.epochs,
                         absolute_impulse=impulse, release_commands=patch.releases)
    result = dict(seed=seed, mode=mode, condition=condition, first_exit_tick=first_exit,
                  exposure_ticks=world.tick, absolute_impulse=impulse,
                  exchange_count=0 if condition == "quiet" else world.tick,
                  grid_epochs=patch.control.epochs)
    return patch, senses, early, result


def probe(patch, *, motor_cut=False):
    """Replay four visual approach histories on independent endpoint copies."""
    forces = {}
    for rate in (-4, -1, 1, 4):
        trial = deepcopy(patch)
        # First wash out the incoming pose and let the existing motor release.
        # Each history ends at the same frame, repeated for one actuation tick.
        for tick in range(73):
            offset = rate*(tick-71) if 60 <= tick <= 71 else 0
            force = trial.exchange(Sensation((HORIZON+tick)*DT, 0, offset))
        forces[rate] = 0. if motor_cut else force
    return dict(force_n=forces, motor_cut=motor_cut,
                passed=forces[-4] < forces[-1] < 0 < forces[1] < forces[4])


def load_model(directory):
    blob = directory / "group1-shard1of1.bin"
    manifest = Path("sw/cartpole/deployment.freeze.v1.json")
    expected = json.loads(manifest.read_text())["weights"]["blob_sha256"]
    if hashlib.sha256(blob.read_bytes()).hexdigest() != expected:
        raise ValueError("checkpoint mismatch")
    return FixedNCA(load_tfjs_weights(directory/"model.json", blob), accepted_format()), expected


def campaign(model, checkpoint):
    conditions = ("live", "disconnected", "yoked", "blind", "quiet")
    baseline, exposure, calibration = [], [], []
    for seed in SEEDS:
        donors = {}
        for mode in ("reflex", "nca8"):
            patch, senses, early, row = expose(seed, mode, model)
            donors[mode] = senses
            baseline.append(early)
            exposure.append(dict(**row, probe=probe(patch)))
            if mode == "reflex":
                calibration.append(dict(**row, probe=probe(patch, motor_cut=True)))
        for condition in conditions[1:]:
            patch, _, _, row = expose(seed, "reflex", condition=condition,
                                      donor=donors["reflex"])
            exposure.append(dict(**row, probe=probe(patch)))
            if condition == "disconnected":
                calibration.append(dict(**row, probe=probe(patch, motor_cut=True)))
    return dict(checkpoint_sha256=checkpoint, tick_seconds=DT, baseline=baseline,
                exposure=exposure, calibration_motor_cut=calibration)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model_dir", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(campaign(*load_model(args.model_dir)), indent=2)+"\n",
                           encoding="utf-8")


if __name__ == "__main__":
    main()
