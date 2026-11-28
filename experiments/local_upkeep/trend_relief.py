"""Compare local sensory forecasts and delayed action-gated relief."""

import argparse
from copy import deepcopy
from itertools import product
import json
from pathlib import Path

from experiments.local_upkeep.action_relief import FORK_TICKS, NEW_SEEDS, PUSH_TICKS, WINDOW_TICKS, run_fork
from experiments.local_upkeep.combine import CONTEXTS, varied_world
from experiments.local_upkeep.reachability import SCHEDULES, live
from experiments.local_upkeep.relief import make_patch, snapshot
from experiments.local_upkeep.sensory_feedback import SensoryTrend
from experiments.local_upkeep.viability_pressure import REFERENCE_SEED
from experiments.organism_boundary.run import Comparator, HORIZON


ARMS = ("relief", "trend", "action_trend")
EVALUATION_SEEDS = (160, 161, 162, 163, 164, 165)


def controller(schedule, arm):
    patch = make_patch(schedule, "relief")
    if arm != "relief":
        for channel, site, hops in zip(patch.channels, (0, 12), (4, 5), strict=True):
            channel.sensory_feedback[site] = SensoryTrend(hops if arm == "action_trend" else None)
    return patch


def shared_history(seed, schedule, arms=ARMS, factory=controller):
    world = varied_world(seed, "standard")
    patches = {arm: factory(schedule, arm) for arm in arms}
    forks, forces = {}, []
    for tick in range(HORIZON):
        if tick in FORK_TICKS:
            forks[tick] = {arm: deepcopy((world, patch)) for arm, patch in patches.items()}
        sample = world.sense()
        own = {arm: patch.exchange(sample) for arm, patch in patches.items()}
        forces.append(own["relief"])
        world.advance(own["relief"])
        if world.outside_balance_envelope():
            break
    return forks, forces


def summarise_fork(fork):
    arms = {}
    for arm in ("delivered", "withheld", "external", "counterpush"):
        run = fork[arm]
        if run is not None:
            arms[arm] = dict(
                tip_strain=run["tip_strain"], first_exit_elapsed=run["first_exit_elapsed"],
                relief_spent=run["relief_spent"], feedback_packets=run["feedback_packets"],
                peak_forecast=max(t["pole_forecast_relief"] for t in run["ticks"]),
                peak_published=max(t["pole_published_feedback"] for t in run["ticks"]),
            )
    return dict(tick=fork["tick"], effect=fork["effect"], benefit_pixel=fork["benefit_pixel"],
                comparable_external=fork["comparable_external"], arms=arms)


def interventions(arms=ARMS, factory=controller):
    records = []
    for seed, schedule in product((REFERENCE_SEED, *NEW_SEEDS), SCHEDULES):
        forks, forces = shared_history(seed, schedule, arms, factory)
        for tick, patches in forks.items():
            if tick+WINDOW_TICKS > len(forces):
                continue
            waveform = forces[tick:tick+PUSH_TICKS]
            rows = {arm: summarise_fork(run_fork(tick, initial, waveform))
                    for arm, initial in patches.items()}
            records.append(dict(seed=seed, schedule=schedule, tick=tick, variants=rows))
    return records


def campaign():
    evaluation = []
    for seed, context, schedule, arm in product(EVALUATION_SEEDS, CONTEXTS, SCHEDULES, ARMS):
        patch = controller(schedule, arm)
        outcome = live(patch, seed, world=varied_world(seed, context))
        evaluation.append(dict(seed=seed, context=context, schedule=schedule, arm=arm,
                               **outcome, **snapshot(patch)))
    return dict(
        evaluation_seeds=EVALUATION_SEEDS, arms=ARMS, interventions=interventions(),
        evaluation=evaluation,
        reflex=[dict(seed=seed, context=context,
                     **live(Comparator(seed, "reflex"), seed, world=varied_world(seed, context)))
                for seed, context in product(EVALUATION_SEEDS, CONTEXTS)],
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(campaign(), separators=(",", ":"))+"\n", encoding="utf-8")
