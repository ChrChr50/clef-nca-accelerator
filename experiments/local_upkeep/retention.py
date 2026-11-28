"""Observer-side controls for early loss of graded motion response."""

import argparse
from copy import deepcopy
import json
from pathlib import Path

from experiments.local_upkeep.events import EventPatch
from experiments.local_upkeep.renewal import DECAY, RENEWAL_RATE
from experiments.local_upkeep.run import capacity
from experiments.local_upkeep.timing import donor_frames
from experiments.organism_boundary.run import HORIZON, World


CHECKPOINTS = (0, 5, 10, 20, 40, 80, 120, 200, 300, HORIZON)
REFERENCE_LAYOUTS = (9, 10, 12)
NEW_LAYOUTS = (16, 17, 18, 19)
WORLD_SEEDS = (12, 102)


def snapshot(patch, tick):
    # Hold the assay law constant across exposures. Keep the stored gains,
    # reserve, fast state, and queued events from the exposure being tested.
    assay = deepcopy(patch)
    assay.decay = assay.renewal_rate = assay.motor_debit = 0.
    return dict(tick=tick, response=capacity(assay), motor_reserve=patch.reserve[7],
                gain_sum=sum(map(sum, patch.gain)), upkeep_spent=patch.upkeep_spent,
                site_updates=patch.visits, messages=patch.messages)


def observe(patch, seed, frames=None, fresh=None):
    world = World(seed)
    first_exit = None
    checkpoints = [fresh]
    for tick in range(1, HORIZON+1):
        sample = world.sense() if frames is None else frames[tick-1]
        force = patch.exchange(sample)
        if frames is None:
            world.advance(force)
            if first_exit is None and world.outside_balance_envelope():
                first_exit = tick
        if tick in CHECKPOINTS:
            checkpoints.append(snapshot(patch, tick))
    return dict(first_exit_tick=first_exit, checkpoints=checkpoints)


def fast_state_checks(rows, donors):
    """Follow up on early failures with both exposure protections enabled."""
    checks = []
    for row in rows:
        fresh, early = row["replay"]["checkpoints"][:2]
        if (not row["fixed_gains"] or not row["free_motor"]
                or not fresh["response"]["resolved"] or early["response"]["resolved"]):
            continue
        layout, schedule, seed = row["layout"], row["schedule"], row["seed"]
        initial = EventPatch(layout, schedule, decay=0., renewal_rate=0., motor_debit=0.)
        exposed = deepcopy(initial)
        for frame in donors[seed][:early["tick"]]:
            exposed.exchange(frame)
        fast_reset = deepcopy(initial)
        fast_reset.reserve = exposed.reserve.copy()
        reserve_reset = deepcopy(exposed)
        reserve_reset.reserve = initial.reserve.copy()
        checks.append(dict(layout=layout, schedule=schedule, seed=seed, tick=early["tick"],
                           fast_reset=capacity(fast_reset), reserve_reset=capacity(reserve_reset)))
    return checks


def campaign():
    donors = {seed: donor_frames(seed) for seed in WORLD_SEEDS}
    rows = []
    for layout in REFERENCE_LAYOUTS + NEW_LAYOUTS:
        for schedule in ("clock", "arrival"):
            # The previous study used traffic as its existing control law.
            initial = EventPatch(layout, schedule, decay=DECAY, renewal_rate=RENEWAL_RATE)
            fresh = snapshot(initial, 0)
            for seed, frames in donors.items():
                for fixed_gains in (False, True):
                    for free_motor in (False, True):
                        patch = deepcopy(initial)
                        if fixed_gains:
                            patch.decay = patch.renewal_rate = 0.
                        if free_motor:
                            patch.motor_debit = 0.
                        rows.append(dict(
                            layout=layout, schedule=schedule, seed=seed,
                            fixed_gains=fixed_gains, free_motor=free_motor,
                            live=observe(deepcopy(patch), seed, fresh=fresh),
                            replay=observe(patch, seed, frames, fresh=fresh),
                        ))
    return dict(checkpoint_ticks=CHECKPOINTS, decay=DECAY, renewal_rate=RENEWAL_RATE,
                reference_layouts=REFERENCE_LAYOUTS, new_layouts=NEW_LAYOUTS, trials=rows,
                fast_state_checks=fast_state_checks(rows, donors))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(campaign(), separators=(",", ":"))+"\n", encoding="utf-8")
