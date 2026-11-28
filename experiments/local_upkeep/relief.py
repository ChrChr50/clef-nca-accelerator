"""Local renewal eligibility during strain relief and action controls."""

import argparse
from itertools import product
import json
from pathlib import Path

from experiments.local_upkeep.combine import CONTEXTS, varied_world
from experiments.local_upkeep.reachability import SCHEDULES, live
from experiments.local_upkeep.viability_pressure import REFERENCE_SEED, controller, metrics
from experiments.organism_boundary.run import Comparator, DT, HORIZON, Sensation


EVALUATION_SEEDS = (148, 149, 150, 151, 152, 153)
ARMS = ("load", "demand", "relief_ignored", "relief")


def make_patch(schedule, arm):
    patch = controller(schedule, "load_and_demand" if arm == "demand" else "load")
    if arm in ("relief_ignored", "relief"):
        for channel in patch.channels:
            channel.enable_receiver_relief(credit=(arm == "relief"))
    return patch


def snapshot(patch):
    return dict(**metrics(patch),
                total_renewal=sum(channel.upkeep_spent for channel in patch.channels),
                relief_link_renewal=sum(channel.relief_upkeep_spent for channel in patch.channels))


def encounter(seed, context, schedule, arm, connected=True):
    world = varied_world(seed, context)
    patch = make_patch(schedule, arm)
    frames, forces, history = [], [], []
    first_exit = None
    for tick in range(1, HORIZON+1):
        sample = world.sense()
        force = patch.exchange(sample)
        frames.append(sample)
        forces.append(force)
        world.advance(force if connected else 0.)
        history.append(snapshot(patch))
        if world.outside_balance_envelope():
            first_exit = tick
            break
    result = dict(seed=seed, context=context, schedule=schedule, arm=arm, connected=connected,
                  first_exit_tick=first_exit, observed_ticks=len(frames), **history[-1])
    return result, frames, forces, history


def record_reference(schedule, arm):
    actual, frames, forces, live_history = encounter(REFERENCE_SEED, "standard", schedule, arm)
    passive, _, _, passive_history = encounter(REFERENCE_SEED, "standard", schedule, arm,
                                              connected=False)
    copy = make_patch(schedule, arm)
    replay_forces, replay_history = [], []
    for sample in frames:
        replay_forces.append(copy.exchange(sample))
        replay_history.append(snapshot(copy))
    assert replay_forces == forces and replay_history == live_history
    common = min(len(live_history), len(passive_history))
    return dict(schedule=schedule, arm=arm, live=actual, disconnected=passive,
                exact_live_replay=True, common_ticks=common, live_at_common=live_history[common-1],
                disconnected_at_common=passive_history[common-1])


def passive_relief(schedule, arm, release):
    patch = make_patch(schedule, arm)
    for tick in range(120):
        tip = 0 if release and tick >= 60 else 100
        patch.exchange(Sensation(tick*DT, 0, tip))
        if tick == 59:
            at_release = snapshot(patch)
    return dict(schedule=schedule, arm=arm, release=release,
                first_half=at_release, end=snapshot(patch))


def campaign():
    return dict(
        arms=ARMS, evaluation_seeds=EVALUATION_SEEDS,
        reference=[record_reference(schedule, arm) for schedule, arm in product(SCHEDULES, ARMS)],
        exposure=[passive_relief(schedule, arm, release)
                  for schedule, arm, release in product(SCHEDULES, ("relief_ignored", "relief"),
                                                         (False, True))],
        evaluation=[encounter(seed, context, schedule, arm)[0]
                    for seed, context, schedule, arm in product(EVALUATION_SEEDS, CONTEXTS, SCHEDULES, ARMS)],
        reflex=[dict(seed=seed, context=context,
                     **live(Comparator(seed, "reflex"), seed, world=varied_world(seed, context)))
                for seed, context in product(EVALUATION_SEEDS, CONTEXTS)],
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(campaign(), separators=(",", ":"))+"\n", encoding="utf-8")
