"""Finite local upkeep on a heterogeneous four-neighbor CartPole patch."""

import argparse
from copy import deepcopy
import json
from pathlib import Path

import numpy as np

from experiments.organism_boundary.run import Comparator, HORIZON, Sensation, World, probe
from experiments.streaming_body.run import Actuator, DT, LIMIT


class Patch:
    """Directed edge state is indexed by sending site and outgoing port."""

    def __init__(self, layout, upkeep="adaptive", *, decay=.003, renewal_rate=.025):
        rng = np.random.default_rng(layout)
        sites = np.arange(16).reshape(4, 4)
        padded = np.pad(sites, 1, constant_values=16)
        self.neighbor = np.stack((padded[:-2, 1:-1], padded[2:, 1:-1],
                                  padded[1:-1, :-2], padded[1:-1, 2:]), axis=-1).reshape(16, 4)
        self.link = self.neighbor != 16
        self.sign = rng.choice([-1., 1.], size=(16, 4))
        self.leak = rng.permutation(np.repeat([.2, .5, .8, .95], 4))
        self.gain = rng.uniform(.15, .4, (16, 4)) * self.link
        self.activity = np.zeros(16)
        self.reserve = np.full(16, .5)
        self.motor = Actuator()
        self.upkeep = upkeep
        self.decay = decay
        self.renewal_rate = renewal_rate
        self.transmissions = 0
        self.writes = 0

    def exchange(self, sample):
        # One registered hop per tick. The padding destination has no receiver.
        signals = self.activity[:, None] * self.gain * self.sign
        incoming = np.bincount(self.neighbor.ravel(), signals.ravel(), minlength=17)[:16]
        load = np.abs(signals)
        support = np.bincount(self.neighbor.ravel(), load.ravel(), minlength=17)[:16]
        incoming[0] += np.tanh(sample.pivot_pixel / 100.)
        incoming[12] += np.tanh(sample.tip_offset_pixel / 100.)
        self.activity = np.tanh(self.leak*self.activity + incoming)
        force = self.motor.advance(float(LIMIT*self.activity[7]*self.reserve[7]))

        # Each site has a fixed background supply. Link occupancy, traffic and
        # motor drive draw from the local stock. No plant score enters the law.
        cost = .001*self.gain.sum(axis=1) + .008*load.sum(axis=1)
        cost[7] += .02*abs(force)/LIMIT
        stock = np.clip(self.reserve + .003 - cost, 0., 1.)
        if self.upkeep != "frozen":
            remaining = self.gain * (1-self.decay)
            neighbors = np.append(np.abs(self.activity), 0.)[self.neighbor]
            preference = (.02 + neighbors) * self.link
            preference /= preference.sum(axis=1, keepdims=True)
            renewal = np.minimum(stock, self.renewal_rate*support)
            if self.upkeep == "cut":
                renewal.fill(0.)
            gain = np.minimum(1., remaining + renewal[:, None]*preference)
            stock -= (gain-remaining).sum(axis=1)
            self.writes += int(np.count_nonzero(gain != self.gain))
            self.gain = gain
        self.reserve = np.clip(stock, 0., 1.)
        self.transmissions += int(np.count_nonzero(signals))
        return force


def graded_margin(forces):
    return min(-forces[-1], forces[1], forces[-1]-forces[-4], forces[4]-forces[1])


def capacity(patch):
    result = probe(patch)
    f = result["force_n"]
    # Also require each sign and grading difference to clear a measurable margin.
    margin = graded_margin(f)
    return dict(forces=f, margin_n=margin, graded=result["passed"], resolved=margin >= .1)


def exposure(layout, seed, arm, initial, *, diagnose=False):
    patch = deepcopy(initial)
    if arm in ("frozen", "cut"):
        patch.upkeep = arm
    world = World(seed)
    reflex = Comparator(seed, "reflex") if arm == "reflex_driven" else None
    first_exit = None
    impulse = 0.
    for tick in range(HORIZON):
        sample = world.sense()
        if arm == "blind":
            sample = Sensation(sample.time, 0, 0)
        force = patch.exchange(sample)
        if arm == "disconnected":
            force = 0.
        if reflex is not None:
            force = reflex.exchange(sample)
        world.advance(force)
        impulse += abs(force)*DT
        if first_exit is None and world.outside_balance_envelope():
            first_exit = tick+1
    row = dict(layout=layout, seed=seed, arm=arm, first_exit_tick=first_exit,
                capacity=capacity(patch), reserve=float(patch.reserve.mean()),
                mean_gain=float(patch.gain[patch.link].mean()), impulse_ns=impulse,
                nonzero_transmissions=patch.transmissions, gain_writes=patch.writes)
    if diagnose:
        # Observer-side sister copies. Each group of variables comes from
        # the fresh patch of exactly the same layout.
        rescues = {}
        for name, fields in (("reserve", ("reserve",)), ("gain", ("gain",)),
                             ("fast", ("activity", "motor")),
                             ("reserve_gain", ("reserve", "gain")),
                             ("all", ("reserve", "gain", "activity", "motor"))):
            trial = deepcopy(patch)
            for field in fields:
                setattr(trial, field, deepcopy(getattr(initial, field)))
            rescues[name] = capacity(trial)
        row["diagnostic_restorations"] = rescues
    return row


def campaign():
    rows = []
    fresh = {}
    for layout in range(8):
        initial = Patch(layout)
        fresh[layout] = capacity(initial)
        for seed in (10, 11, 100, 101):
            for arm in ("live", "blind", "disconnected", "reflex_driven", "frozen", "cut"):
                rows.append(exposure(layout, seed, arm, initial,
                                     diagnose=arm == "live" and fresh[layout]["resolved"]))
    return dict(ticks=HORIZON, dt=DT, fresh=fresh, trials=rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(campaign(), indent=2)+"\n", encoding="utf-8")
