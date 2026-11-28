"""Factorial observer experiment for gain evolution and renewal spending."""

import argparse
from copy import deepcopy
from itertools import product
import json
from pathlib import Path

from experiments.local_upkeep.combine import CombiningPatch, varied_world
from experiments.local_upkeep.joint_retention import SEEDS, readout
from experiments.local_upkeep.reachability import SCHEDULES
from experiments.organism_boundary.run import HORIZON


ARMS = {
    "evolve_pay": (True, True),
    "evolve_waive": (True, False),
    "freeze_pay": (False, True),
    "freeze_waive": (False, False),
}


def controller(schedule, arm):
    evolve, pay = ARMS[arm]
    patch = CombiningPatch(schedule, "normal", "linear", (-1, -1))
    for channel in patch.channels:
        channel.charge_renewal = pay
        if not evolve and pay:
            channel.shadow_gain = deepcopy(channel.gain)
        elif not evolve:
            channel.decay = channel.renewal_rate = 0.
    return patch


def observe(patch, sample, initial):
    row = readout(patch, sample)
    row["motor_renewal_spent"] = [channel.motor_upkeep_spent for channel in patch.channels]
    row["gain_change"] = [
        sum(abs(gain-original) for gains, originals in zip(channel.gain, start, strict=True)
            for gain, original in zip(gains, originals, strict=True))
        for channel, start in zip(patch.channels, initial, strict=True)
    ]
    return row


def live(seed, schedule, arm):
    return observe_live(controller(schedule, arm), varied_world(seed, "standard"))


def observe_live(patch, world):
    initial = [deepcopy(channel.gain) for channel in patch.channels]
    samples, rows = [], []
    for tick in range(1, HORIZON+1):
        sample = world.sense()
        samples.append(sample)
        row = observe(patch, sample, initial)
        world.advance(row["force"])
        rows.append(row)
        if world.outside_balance_envelope():
            return dict(first_exit_tick=tick, rows=rows), samples
    return dict(first_exit_tick=None, rows=rows), samples


def replay(schedule, arm, samples):
    return observe_replay(controller(schedule, arm), samples)


def observe_replay(patch, samples):
    initial = [deepcopy(channel.gain) for channel in patch.channels]
    return [observe(patch, sample, initial) for sample in samples]


def campaign():
    cases = []
    for seed, schedule in product(SEEDS, SCHEDULES):
        results = {arm: live(seed, schedule, arm) for arm in ARMS}
        cases.append(dict(
            seed=seed, schedule=schedule,
            live={arm: live_result for arm, (live_result, _) in results.items()},
            matched={source: {arm: replay(schedule, arm, results[source][1]) for arm in ARMS}
                     for source in ("evolve_pay", "freeze_waive")},
        ))
    return dict(arms=ARMS, cases=cases)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(campaign(), separators=(",", ":"))+"\n", encoding="utf-8")
