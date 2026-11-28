"""Observer-only local response maps on paired CartPole visual histories."""

import argparse
from copy import deepcopy
from dataclasses import replace
from itertools import product
import json
import math
from pathlib import Path

from experiments.local_upkeep.transfer import LAYOUT, SCHEDULE, pair
from experiments.organism_boundary.run import Sensation
from experiments.streaming_body.run import LIMIT


END_OFFSETS = (8, 38)
PULSE_TICKS = 12
POST_TICKS = 6
PIXELS_PER_TICK = 2
MOTOR_SITE = 7
REGIMES = {"normal": {}, "fixed": dict(fixed_gains=True, free_motor=True)}


def perturb(sample, elapsed, pivot, tip):
    # Positive polarity means a positive approach slope at the common pose.
    amplitude = -PIXELS_PER_TICK*max(0, min(elapsed, PULSE_TICKS-elapsed))
    return replace(sample, pivot_pixel=sample.pivot_pixel+pivot*amplitude,
                   tip_offset_pixel=sample.tip_offset_pixel+tip*amplitude)


def trace(initial, frames, pivot, tip):
    patch, reflex = deepcopy(initial)
    rows = []
    for elapsed, base in enumerate(frames, start=1):
        sample = perturb(base, elapsed, pivot, tip)
        previous = patch.activity[MOTOR_SITE]
        force = patch.exchange(sample)
        reflex_force = reflex.exchange(sample)
        held = [patch.inbox[MOTOR_SITE][peer][0] for peer in patch.peers[MOTOR_SITE]]
        self_drive = patch.leak[MOTOR_SITE]*previous
        # Every captured frame advances one full common-clock transition.
        assert math.isclose(math.tanh(self_drive+sum(held)), patch.activity[MOTOR_SITE],
                            abs_tol=1e-12)
        rows.append(dict(
            activity=patch.activity.copy(), held_drive=held, self_drive=self_drive,
            motor_reserve=patch.reserve[MOTOR_SITE], force=force, reflex_force=reflex_force,
            target=patch.motor.commands[-1], reflex_target=reflex.motor.commands[-1],
        ))
    return rows


def contrast(high, low):
    """Decompose the paired difference at the matched visual endpoint."""
    high = high[PULSE_TICKS-1]
    low = low[PULSE_TICKS-1]
    incoming = [a-b for a, b in zip(high["held_drive"], low["held_drive"])]
    self_drive = high["self_drive"]-low["self_drive"]
    high_drive = sum(high["held_drive"])+high["self_drive"]
    low_drive = sum(low["held_drive"])+low["self_drive"]
    # Equalize the two values of one arriving signal at their midpoint.
    # Everything else stays as observed on that same transition.
    equalized = [
        LIMIT*(math.tanh(high_drive-difference/2)*high["motor_reserve"]
               -math.tanh(low_drive+difference/2)*low["motor_reserve"])
        for difference in incoming
    ]
    return dict(held_drive=incoming, self_drive=self_drive,
                full_drive=sum(incoming)+self_drive,
                motor_activity=high["activity"][MOTOR_SITE]-low["activity"][MOTOR_SITE],
                target=high["target"]-low["target"],
                target_with_peer_equalized=equalized,
                reflex_target=high["reflex_target"]-low["reflex_target"])


def interaction(trials):
    """Difference between tip contrasts under opposite cart perturbations."""
    positive = contrast(trials[1, 1], trials[1, -1])
    negative = contrast(trials[-1, 1], trials[-1, -1])
    return {key: positive[key]-negative[key] for key in
            ("full_drive", "motor_activity", "target", "reflex_target")}


def run_window(seed, frames, endpoint):
    # endpoint is a frame index. The twelve-frame pulse ends at this index.
    start = endpoint-PULSE_TICKS+1
    result = {}
    for regime, params in REGIMES.items():
        patch, reflex = pair(seed, **params)
        for sample in frames[:start]:
            patch.exchange(sample)
            reflex.exchange(sample)
        trials = {(pivot, tip): trace((patch, reflex), frames[start:endpoint+POST_TICKS+1], pivot, tip)
                  for pivot, tip in product((-1, 0, 1), repeat=2)}
        result[regime] = dict(
            pivot=contrast(trials[1, 0], trials[-1, 0]),
            tip=contrast(trials[0, 1], trials[0, -1]),
            interaction=interaction(trials),
            trials=[dict(pivot=pivot, tip=tip, rows=rows) for (pivot, tip), rows in trials.items()],
        )
    return result


def campaign(transfer):
    if (transfer["layout"], transfer["schedule"]) != (LAYOUT, SCHEDULE):
        raise ValueError("transfer records must use the same layout and schedule as the replay")
    cases = []
    for case in transfer["cases"]:
        seed = case["seed"]
        for source, recorded in case["sources"].items():
            frames = [Sensation(f["time"], f["pivot_pixel"], f["tip_offset_pixel"])
                      for f in recorded["frames"]]
            for offset in END_OFFSETS:
                endpoint = case["comparison_ticks"]-1-offset
                cases.append(dict(seed=seed, source=source, endpoint_tick=endpoint,
                                  offset=offset, regimes=run_window(seed, frames, endpoint)))
    patch, _ = pair(transfer["cases"][0]["seed"])
    return dict(layout=transfer["layout"], schedule=transfer["schedule"], cases=cases,
                motor_peers=patch.peers[MOTOR_SITE], pulse_ticks=PULSE_TICKS,
                pixels_per_tick=PIXELS_PER_TICK, post_ticks=POST_TICKS)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("transfer", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    source = json.loads(args.transfer.read_text(encoding="utf-8"))
    args.output.write_text(json.dumps(campaign(source), separators=(",", ":"))+"\n", encoding="utf-8")
