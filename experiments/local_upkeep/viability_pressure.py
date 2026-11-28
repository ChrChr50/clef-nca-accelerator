"""Let visual displacement tax local reserve during the control problem."""

import argparse
from itertools import product
import json
from pathlib import Path

from experiments.local_upkeep.combine import CONTEXTS, varied_world
from experiments.local_upkeep.reachability import SCHEDULES, live
from experiments.local_upkeep.renewal_limits import limited_patch
from experiments.organism_boundary.run import Comparator, DT, Sensation


REFERENCE_SEED = 138
EVALUATION_SEEDS = (142, 143, 144, 145, 146, 147)
ARMS = {
    "standard": (False, False),
    "load": (True, False),
    "demand": (False, True),
    "load_and_demand": (True, True),
}
SENSORY_LOAD = .006
HELD_OFFSETS = (0, -40, 40, -100, 100)
HELD_TICKS = 100


def controller(schedule, arm):
    load, demand = ARMS[arm]
    patch = limited_patch(schedule, "gain_limit")
    for channel in patch.channels:
        if load:
            channel.enable_sensory_load(SENSORY_LOAD)
        if demand:
            channel.enable_receiver_demand()
    return patch


def metrics(patch):
    cart, pole = patch.channels
    return dict(
        sensor_reserve=[cart.reserve[0], pole.reserve[12]],
        sensor_load_requested=[channel.sensory_load_requested for channel in patch.channels],
        motor_reserve=[channel.reserve[7] for channel in patch.channels],
        visits=sum(channel.visits for channel in patch.channels),
        activity_messages=sum(channel.messages for channel in patch.channels),
        need_messages=sum(channel.need_messages for channel in patch.channels),
    )


def hold(schedule, arm, offset):
    patch = controller(schedule, arm)
    for tick in range(HELD_TICKS):
        patch.exchange(Sensation(tick*DT, 0, offset))
    return dict(schedule=schedule, arm=arm, offset_pixel=offset, **metrics(patch))


def encounter(seed, context, schedule, arm):
    patch = controller(schedule, arm)
    result = live(patch, seed, world=varied_world(seed, context))
    return dict(seed=seed, context=context, schedule=schedule, arm=arm, **result, **metrics(patch))


def campaign():
    return dict(
        arms=ARMS, reference_seed=REFERENCE_SEED, evaluation_seeds=EVALUATION_SEEDS,
        sensory_load=SENSORY_LOAD, held_ticks=HELD_TICKS,
        held=[hold(schedule, arm, offset)
              for schedule, arm, offset in product(SCHEDULES, ARMS, HELD_OFFSETS)],
        reference=[encounter(REFERENCE_SEED, "standard", schedule, arm)
                   for schedule, arm in product(SCHEDULES, ARMS)],
        evaluation=[encounter(seed, context, schedule, arm)
                    for seed, context, schedule, arm in product(EVALUATION_SEEDS, CONTEXTS,
                                                                 SCHEDULES, ARMS)],
        reflex=[dict(seed=seed, context=context,
                     **live(Comparator(seed, "reflex"), seed, world=varied_world(seed, context)))
                for seed, context in product(EVALUATION_SEEDS, CONTEXTS)],
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(campaign(), separators=(",", ":"))+"\n", encoding="utf-8")
