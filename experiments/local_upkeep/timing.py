"""Paired timing, timescale and endpoint interventions for the upkeep patch."""

import argparse
from copy import deepcopy
import json
from pathlib import Path

import numpy as np

from experiments.local_upkeep.events import EventPatch
from experiments.local_upkeep.run import Patch, capacity
from experiments.organism_boundary.run import Comparator, HORIZON, World


def donor_frames(seed):
    world = World(seed)
    reflex = Comparator(seed, "reflex")
    frames = []
    for _ in range(HORIZON):
        sample = world.sense()
        frames.append(sample)
        world.advance(reflex.exchange(sample))
    return frames


def gains(patch):
    if isinstance(patch, EventPatch):
        return np.concatenate(patch.gain)
    return patch.gain[patch.link]


def trial(initial, seed, replay=None, diagnose=False):
    patch = deepcopy(initial)
    world = World(seed)
    first_exit = None
    for tick in range(HORIZON):
        sample = world.sense() if replay is None else replay[tick]
        force = patch.exchange(sample)
        if replay is None:
            world.advance(force)
            if first_exit is None and world.outside_balance_envelope():
                first_exit = tick+1
    row = dict(end=capacity(patch), first_exit_tick=first_exit,
               gains=gains(patch).tolist(), mean_stock=float(np.mean(patch.reserve)))
    if isinstance(patch, EventPatch):
        row.update(visits=patch.visits, edge_checks=patch.edge_checks,
                   messages=patch.messages, deadlines=patch.deadlines,
                   multi_batches=patch.multi_batches, sensor_checks=patch.sensor_checks,
                   pending_items=sum(map(len, patch.batches.values())))
    else:
        row.update(visits=16*HORIZON, edge_checks=48*HORIZON,
                   nonzero_transmissions=patch.transmissions, gain_writes=patch.writes)
    if diagnose:
        row["rescues"] = {}
        for field in ("reserve", "gain"):
            sister = deepcopy(patch)
            for key in ("activity", "motor", field):
                setattr(sister, key, deepcopy(getattr(initial, key)))
            row["rescues"][field+"_fast"] = capacity(sister)
    return row


def campaign():
    rows = []
    layouts = (1, 2, 8, 9)
    donors = {seed: donor_frames(seed) for seed in (10, 11, 100, 101)}
    for layout in layouts:
        for schedule in ("original", "clock", "arrival"):
            rates = [(.003, .025), (.00075, .025), (.003, .00625)]
            for decay, renewal in rates:
                kwargs = dict(decay=decay, renewal_rate=renewal)
                if schedule == "original":
                    initial = Patch(layout, **kwargs)
                else:
                    initial = EventPatch(layout, schedule, **kwargs)
                fresh = capacity(initial)
                for seed in donors:
                    diagnostic = (layout == 1 and schedule == "original"
                                  and (decay, renewal) == rates[0])
                    if seed in (11, 101) and not diagnostic:
                        continue
                    for mode in ("live", "replay"):
                        trace = donors[seed] if mode == "replay" else None
                        row = trial(initial, seed, trace, diagnose=diagnostic and mode=="live")
                        rows.append(dict(layout=layout, seed=seed, mode=mode, schedule=schedule,
                                         decay=decay, renewal_rate=renewal, fresh=fresh, **row))
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(campaign(), indent=1)+"\n", encoding="utf-8")
