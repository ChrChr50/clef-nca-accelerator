"""Observer-selected local link configurations and held-out live controls."""

import argparse
from copy import deepcopy
from itertools import product
import json
from pathlib import Path
from statistics import median

from experiments.local_upkeep.events import EventPatch
from experiments.local_upkeep.pathways import MOTOR_SITE, PULSE_TICKS, perturb
from experiments.local_upkeep.retention import DECAY, RENEWAL_RATE
from experiments.local_upkeep.timing import donor_frames
from experiments.local_upkeep.transfer import LAYOUT
from experiments.organism_boundary.run import Comparator, HORIZON, World


DEVELOPMENT_SEEDS = (13, 14, 103)
EVALUATION_SEEDS = (107, 108, 109, 110, 111, 112)
SCHEDULES = ("clock", "arrival")
REGIMES = ("normal", "protected")
BASELINE = (1, 1, 1)
REPLAY_ENDPOINTS = (55, 90)


def routed_patch(schedule, regime, mask):
    """Apply the observer's configuration before the first microstate update."""
    protected = regime == "protected"
    patch = EventPatch(LAYOUT, schedule, decay=0. if protected else DECAY,
                       renewal_rate=0. if protected else RENEWAL_RATE,
                       motor_debit=0. if protected else .02)
    for peer, polarity in zip(patch.peers[MOTOR_SITE], mask, strict=True):
        port = patch.peers[peer].index(MOTOR_SITE)
        patch.sign[peer][port] *= polarity
    return patch


def live(controller, seed, *, world=None):
    if world is None:
        world = World(seed)
    for tick in range(1, HORIZON+1):
        world.advance(controller.exchange(world.sense()))
        if world.outside_balance_envelope():
            return dict(first_exit_tick=tick, observed_ticks=tick)
    return dict(first_exit_tick=None, observed_ticks=HORIZON)


def test_configuration(mask, seeds):
    return [
        dict(seed=seed, schedule=schedule, regime=regime,
             **live(routed_patch(schedule, regime, mask), seed))
        for schedule in SCHEDULES for regime in REGIMES for seed in seeds
    ]


def select(configurations, regime):
    def rank(config):
        trials = [row for row in config["live"] if row["regime"] == regime]
        ticks = [row["observed_ticks"] for row in trials]
        # Prefer repeatable duration across seeds and schedules. On exact ties,
        # prefer the smaller intervention and then the fixed enumeration order.
        return (sum(row["first_exit_tick"] is None for row in trials), min(ticks),
                median(ticks), -sum(value != 1 for value in config["mask"]))
    return max(configurations, key=rank)["mask"]


def replay_contrasts(mask, seed, frames, schedule, regime):
    patch = routed_patch(schedule, regime, mask)
    return replay_controller_contrasts(patch, seed, frames, schedule, regime)


def replay_controller_contrasts(patch, seed, frames, schedule, regime):
    reflex = Comparator(seed, "reflex")
    rows = []
    start_ticks = {end-PULSE_TICKS+1: end for end in REPLAY_ENDPOINTS}
    for tick, base in enumerate(frames[:max(REPLAY_ENDPOINTS)+1]):
        if tick in start_ticks:
            end = start_ticks[tick]
            for cue in ("pivot", "tip"):
                targets = []
                reference = []
                for polarity in (-1, 1):
                    branch, control = deepcopy((patch, reflex))
                    for elapsed, sample in enumerate(frames[tick:end+1], start=1):
                        sample = perturb(sample, elapsed, polarity if cue == "pivot" else 0,
                                         polarity if cue == "tip" else 0)
                        branch.exchange(sample)
                        control.exchange(sample)
                    targets.append(branch.motor.commands[-1])
                    reference.append(control.motor.commands[-1])
                rows.append(dict(seed=seed, schedule=schedule, regime=regime, cue=cue,
                                 endpoint=end, target_delta=targets[1]-targets[0],
                                 reference_delta=reference[1]-reference[0]))
        patch.exchange(base)
        reflex.exchange(base)
    return rows


def campaign():
    initial = routed_patch("clock", "normal", BASELINE)
    configurations = [
        dict(mask=mask, live=test_configuration(mask, DEVELOPMENT_SEEDS))
        for mask in product((-1, 0, 1), repeat=len(initial.peers[MOTOR_SITE]))
    ]
    selected = {regime: select(configurations, regime) for regime in REGIMES}
    donors = {seed: donor_frames(seed) for seed in EVALUATION_SEEDS}
    evaluation = []
    for mask in dict.fromkeys((BASELINE, *selected.values())):
        replay = [row for seed, frames in donors.items()
                  for schedule in SCHEDULES for regime in REGIMES
                  for row in replay_contrasts(mask, seed, frames, schedule, regime)]
        evaluation.append(dict(mask=mask, live=test_configuration(mask, EVALUATION_SEEDS),
                               replay=replay))
    references = [dict(seed=seed, **live(Comparator(seed, "reflex"), seed))
                  for seed in EVALUATION_SEEDS]
    return dict(layout=LAYOUT, peers=initial.peers[MOTOR_SITE], development=configurations,
                selected=selected, evaluation=evaluation, reflex=references,
                development_seeds=DEVELOPMENT_SEEDS, evaluation_seeds=EVALUATION_SEEDS)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(campaign(), separators=(",", ":"))+"\n", encoding="utf-8")
