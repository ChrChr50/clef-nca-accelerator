"""Test updated action-effect estimates and sustained upright control."""

import argparse
from itertools import product
import json
import math
from pathlib import Path

from experiments.local_upkeep.combine import CONTEXTS, varied_world
from experiments.local_upkeep.reachability import SCHEDULES
from experiments.local_upkeep.relief import snapshot
from experiments.local_upkeep.sensory_feedback import ActionEffectTrend
from experiments.local_upkeep.trend_relief import controller as trend_controller, interventions
from experiments.local_upkeep.viability_pressure import REFERENCE_SEED
from experiments.organism_boundary.run import Comparator, DT, HORIZON


ARMS = ("relief", "action_trend", "learned")
EVALUATION_SEEDS = (166, 167, 168, 169, 170, 171)
EXTENDED_TICKS = 2000
UPRIGHT_RADIANS = math.radians(3)


def controller(schedule, arm):
    patch = trend_controller(schedule, "relief" if arm == "learned" else arm)
    if arm == "learned":
        for channel, site, delay in zip(patch.channels, (0, 12), (4, 5), strict=True):
            channel.sensory_feedback[site] = ActionEffectTrend(delay)
    return patch


def run(seed, context, schedule, arm):
    world = varied_world(seed, context)
    reflex = arm == "reflex"
    patch = Comparator(seed, "reflex") if reflex else controller(schedule, arm)
    upright = consecutive = longest = 0
    envelope_exit = pole_exit = cart_exit = None
    work = None
    for tick in range(1, EXTENDED_TICKS+1):
        world.advance(patch.exchange(world.sense()))
        x, _, angle, _ = world.plant.state
        if tick <= HORIZON:
            consecutive = consecutive+1 if abs(angle) <= UPRIGHT_RADIANS else 0
            upright += int(consecutive > 0)
            longest = max(longest, consecutive)
        angle_exceeded = abs(angle) > world.plant.theta_threshold
        travel_exceeded = abs(x) > world.plant.x_threshold
        if angle_exceeded:
            pole_exit = tick
        if travel_exceeded:
            cart_exit = tick
        if world.outside_balance_envelope():
            envelope_exit = tick
        if tick == HORIZON or envelope_exit is not None:
            if not reflex and work is None:
                work = snapshot(patch)
        if envelope_exit is not None:
            break
    insights = {}
    if arm == "learned":
        models = [channel.sensory_feedback[site]
                  for channel, site in zip(patch.channels, (0, 12), strict=True)]
        insights = dict(model_samples=[m.samples for m in models],
                        final_coefficients=[m.coefficient for m in models])
    return dict(seed=seed, context=context, schedule=schedule, arm=arm,
                exit_tick=envelope_exit, pole_exit_tick=pole_exit, cart_exit_tick=cart_exit,
                elapsed_seconds=tick*DT, scored_ticks=min(tick,HORIZON),
                passed_three_seconds=envelope_exit is None or envelope_exit > HORIZON,
                upright_ticks=upright, longest_upright_ticks=longest, **(work or {}), **insights)


def campaign():
    return dict(
        evaluation_seeds=EVALUATION_SEEDS, arms=ARMS, extended_ticks=EXTENDED_TICKS,
        upright_degrees=math.degrees(UPRIGHT_RADIANS),
        reference=[run(REFERENCE_SEED, "standard", schedule, arm)
                   for schedule, arm in product(SCHEDULES, ARMS)],
        interventions=interventions(ARMS, controller),
        evaluation=[run(seed, context, schedule, arm)
                    for seed, context, schedule, arm in product(EVALUATION_SEEDS, CONTEXTS, SCHEDULES, ARMS)],
        reflex=[run(seed, context, "clock", "reflex")
                for seed, context in product(EVALUATION_SEEDS, CONTEXTS)],
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(campaign(), separators=(",", ":"))+"\n", encoding="utf-8")
