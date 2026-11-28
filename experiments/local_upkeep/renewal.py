"""Paired retention and local gain-loss experiment for two upkeep rules."""

import argparse
from copy import deepcopy
import json
from pathlib import Path

from experiments.local_upkeep.events import EventPatch
from experiments.local_upkeep.run import capacity
from experiments.local_upkeep.timing import donor_frames
from experiments.organism_boundary.run import HORIZON, World


REFERENCE_LAYOUTS = (1, 9)
EVALUATION_LAYOUTS = tuple(range(10, 16))
WORLD_SEEDS = (12, 102)
DECAY = .00075
RENEWAL_RATE = .025
LESION_SITE = 5
LESION_SCALE = .5
LESION_TICK = HORIZON // 2


def measure(patch):
    return dict(
        response=capacity(patch),
        site_updates=patch.visits,
        edge_checks=patch.edge_checks,
        messages=patch.messages,
        upkeep_spent=patch.upkeep_spent,
        reserve=patch.reserve.copy(),
        gains=[edges.copy() for edges in patch.gain],
    )


def run_live(initial, seed):
    patch = deepcopy(initial)
    world = World(seed)
    first_exit = None
    for tick in range(HORIZON):
        world.advance(patch.exchange(world.sense()))
        if first_exit is None and world.outside_balance_envelope():
            first_exit = tick+1
    return dict(first_exit_tick=first_exit, end=measure(patch))


def run_replay(initial, frames):
    sham = deepcopy(initial)
    for sample in frames[:LESION_TICK]:
        sham.exchange(sample)
    damaged = deepcopy(sham)
    damaged.gain[LESION_SITE] = [gain*LESION_SCALE for gain in damaged.gain[LESION_SITE]]
    at_lesion = dict(sham=measure(sham), damaged=measure(damaged))
    for sample in frames[LESION_TICK:]:
        sham.exchange(sample)
        damaged.exchange(sample)
    return dict(at_lesion=at_lesion, end=dict(sham=measure(sham), damaged=measure(damaged)))


def campaign():
    donors = {seed: donor_frames(seed) for seed in WORLD_SEEDS}
    rows = []
    for layout in REFERENCE_LAYOUTS + EVALUATION_LAYOUTS:
        for schedule in ("clock", "arrival"):
            for upkeep in ("traffic", "change"):
                initial = EventPatch(layout, schedule, decay=DECAY,
                                     renewal_rate=RENEWAL_RATE, upkeep=upkeep)
                fresh = capacity(initial)
                for seed, frames in donors.items():
                    rows.append(dict(
                        layout=layout, schedule=schedule, upkeep=upkeep, seed=seed,
                        fresh=fresh, live=run_live(initial, seed),
                        replay=run_replay(initial, frames),
                    ))
    return dict(decay=DECAY, renewal_rate=RENEWAL_RATE, lesion_tick=LESION_TICK,
                lesion_site=LESION_SITE, lesion_scale=LESION_SCALE, trials=rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(campaign(), separators=(",", ":"))+"\n", encoding="utf-8")
