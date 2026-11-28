"""Separate recurrent histories and combine their requests at one actuator."""

import argparse
from dataclasses import replace
from itertools import product
import json
from pathlib import Path

from experiments.local_upkeep.reachability import (
    BASELINE, REGIMES, SCHEDULES, live, replay_controller_contrasts, routed_patch, select,
)
from experiments.local_upkeep.timing import donor_frames
from experiments.organism_boundary.run import Comparator
from experiments.streaming_body.run import Actuator


DEVELOPMENT_SEEDS = (107, 108, 109)
EVALUATION_SEEDS = (120, 121, 122, 123, 124, 125)
WIRINGS = ("mixed", "separate")
MOTOR_LINK_CONTROL = (0, 1, -1)


class ParallelPatch:
    """Two matched histories share a single ordinary actuator."""

    def __init__(self, schedule, regime, wiring, mask):
        self.channels = (routed_patch(schedule, regime, BASELINE),
                         routed_patch(schedule, regime, BASELINE))
        self.motor = Actuator()
        self.wiring = wiring
        self.mask = mask
        for channel in self.channels:
            channel.motor = self.motor

    def exchange(self, sample):
        if self.wiring == "separate":
            samples = (replace(sample, tip_offset_pixel=0), replace(sample, pivot_pixel=0))
        else:
            samples = (sample, sample)
        for channel, observation in zip(self.channels, samples, strict=True):
            channel.advance_inputs(observation)
        targets = tuple(channel.force_target() for channel in self.channels)
        return self.motor.advance(self.combine(targets))

    def combine(self, targets):
        return sum(weight*target for weight, target in zip(self.mask, targets, strict=True))/2


def make_patch(schedule, regime, wiring, mask):
    if wiring == "original":
        return routed_patch(schedule, regime, BASELINE)
    if wiring == "motor_links":
        return routed_patch(schedule, regime, mask)
    return ParallelPatch(schedule, regime, wiring, mask)


def live_trials(wiring, mask, seeds):
    trials = []
    for schedule, regime, seed in product(SCHEDULES, REGIMES, seeds):
        patch = make_patch(schedule, regime, wiring, mask)
        result = live(patch, seed)
        channels = patch.channels if isinstance(patch, ParallelPatch) else (patch,)
        trials.append(dict(seed=seed, schedule=schedule, regime=regime, **result,
                           visits=sum(channel.visits for channel in channels),
                           messages=sum(channel.messages for channel in channels)))
    return trials


def evaluate(wiring, mask, donors):
    replay = []
    for schedule, regime, (seed, frames) in product(SCHEDULES, REGIMES, donors.items()):
        patch = make_patch(schedule, regime, wiring, mask)
        replay.extend(replay_controller_contrasts(patch, seed, frames, schedule, regime))
    return dict(wiring=wiring, mask=mask, replay=replay, live=live_trials(wiring, mask, donors))


def campaign():
    development = {}
    for wiring in WIRINGS:
        development[wiring] = [
            dict(mask=mask, live=live_trials(wiring, mask, DEVELOPMENT_SEEDS))
            for mask in product((-1, 0, 1), repeat=2)
        ]
    selected = {wiring: {regime: select(rows, regime) for regime in REGIMES}
                for wiring, rows in development.items()}
    donors = {seed: donor_frames(seed) for seed in EVALUATION_SEEDS}
    cases = [("original", None), ("motor_links", MOTOR_LINK_CONTROL)]
    for wiring, masks in selected.items():
        cases.extend((wiring, mask) for mask in dict.fromkeys(masks.values()))
    evaluation = [evaluate(wiring, mask, donors) for wiring, mask in cases]
    return dict(development_seeds=DEVELOPMENT_SEEDS, evaluation_seeds=EVALUATION_SEEDS,
                development=development, selected=selected, evaluation=evaluation,
                silent=live_trials("separate", (0, 0), EVALUATION_SEEDS),
                reflex=[dict(seed=seed, **live(Comparator(seed, "reflex"), seed))
                        for seed in EVALUATION_SEEDS])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(campaign(), separators=(",", ":"))+"\n", encoding="utf-8")
