"""Separate upkeep effects and perturb a working two-path controller."""

import argparse
from copy import deepcopy
from itertools import product
import json
from pathlib import Path

from experiments.local_upkeep.combine import CombiningPatch, varied_world
from experiments.local_upkeep.retention import DECAY, RENEWAL_RATE
from experiments.organism_boundary.run import HORIZON


REFERENCE_SEED = 131
SEEDS = (REFERENCE_SEED, 130, 132, 134)
REGIMES = {
    "normal": (False, False),
    "fixed_gains": (True, False),
    "free_motor": (False, True),
    "protected": (True, True),
}
FORK_TICKS = (150, 300)
KICKS = {
    "sham": (0., 0.),
    "cart_negative": (-.12, 0.),
    "cart_positive": (.12, 0.),
    "pole_negative": (0., -.08),
    "pole_positive": (0., .08),
}
MUTES = {"both": None, "cart_muted": 0, "tip_muted": 1}
RECOVERY_TICKS = 150
RECOVERY_HOLD = 20
CART_TOLERANCE = .10
ANGLE_TOLERANCE = .025


def controller(regime):
    fixed, waive = REGIMES[regime]
    patch = CombiningPatch("clock", "normal", "linear", (-1, -1))
    for channel in patch.channels:
        channel.decay = 0. if fixed else DECAY
        channel.renewal_rate = 0. if fixed else RENEWAL_RATE
        if waive:
            channel.motor_debit = 0.
    return patch


def readout(patch, sample):
    applied = patch.exchange(sample)
    return dict(
        force=applied,
        request=patch.motor.commands[-1],
        contributions=[-.5*channel.force_target() for channel in patch.channels],
        reserve=[channel.reserve[7] for channel in patch.channels],
        activity=[channel.activity[7] for channel in patch.channels],
        renewal_spent=[channel.upkeep_spent for channel in patch.channels],
    )


def roll(world, patch, capture=()):
    rows = []
    forks = {}
    for tick in range(world.tick, HORIZON):
        if tick in capture:
            forks[tick] = deepcopy((world, patch))
        sample = world.sense()
        row = readout(patch, sample)
        world.advance(row["force"])
        rows.append(dict(state=world.plant.state.tolist(), **row))
        if world.outside_balance_envelope():
            return rows, tick+1, forks
    return rows, None, forks


def replay(samples, regime):
    patch = controller(regime)
    return [readout(patch, sample) for sample in samples]


def donor(seed, regime):
    world = varied_world(seed, "standard")
    patch = controller(regime)
    samples = []
    while world.tick < HORIZON and not world.outside_balance_envelope():
        sample = world.sense()
        samples.append(sample)
        world.advance(patch.exchange(sample))
    return samples


def recovery(rows, sham):
    within = 0
    departed = None
    for index, (kicked, reference) in enumerate(zip(rows[:RECOVERY_TICKS], sham)):
        x, _, theta, _ = kicked["state"]
        sx, _, stheta, _ = reference["state"]
        if abs(x-sx) <= CART_TOLERANCE and abs(theta-stheta) <= ANGLE_TOLERANCE:
            if departed is not None:
                within += 1
                if within == RECOVERY_HOLD:
                    return dict(departed_elapsed_tick=departed, recovered_elapsed_tick=index+1)
        else:
            if departed is None:
                departed = index+1
            within = 0
    return dict(departed_elapsed_tick=departed, recovered_elapsed_tick=None)


def perturb_fork(tick, snapshot):
    trials = {}
    for kick, view in product(KICKS, MUTES):
        world, patch = deepcopy(snapshot)
        cart, pole = KICKS[kick]
        world.plant.state[1] += cart
        world.plant.state[3] += pole
        patch.mute = MUTES[view]
        rows, first_exit, _ = roll(world, patch)
        trials[kick, view] = dict(kick=kick, view=view, first_exit_tick=first_exit, rows=rows)
    reference = trials["sham", "both"]["rows"]
    for trial in trials.values():
        trial.update(recovery(trial["rows"], reference))
    return dict(fork_tick=tick, trials=list(trials.values()))


def campaign():
    cases = []
    for seed in SEEDS:
        live = {}
        for regime in REGIMES:
            capture = FORK_TICKS if seed == REFERENCE_SEED else ()
            rows, first_exit, forks = roll(varied_world(seed, "standard"), controller(regime), capture)
            live[regime] = dict(first_exit_tick=first_exit, rows=rows,
                                forks=[perturb_fork(tick, snapshot) for tick, snapshot in forks.items()])
        donors = {source: donor(seed, source) for source in ("normal", "protected")}
        matched = {source: {regime: replay(samples, regime) for regime in REGIMES}
                   for source, samples in donors.items()}
        cases.append(dict(seed=seed, live=live, matched=matched))
    return dict(cases=cases, reference_seed=REFERENCE_SEED, fork_ticks=FORK_TICKS,
                kicks=KICKS, recovery_ticks=RECOVERY_TICKS, recovery_hold=RECOVERY_HOLD,
                cart_tolerance=CART_TOLERANCE, angle_tolerance=ANGLE_TOLERANCE)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(campaign(), separators=(",", ":"))+"\n", encoding="utf-8")
