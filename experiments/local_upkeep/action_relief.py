"""Observer-only causal probes of strain relief attributable to a push."""

import argparse
from copy import deepcopy
from itertools import product
import json
from pathlib import Path
from statistics import mean

from experiments.local_upkeep.combine import varied_world
from experiments.local_upkeep.reachability import SCHEDULES
from experiments.local_upkeep.relief import make_patch, snapshot
from experiments.local_upkeep.viability_pressure import REFERENCE_SEED
from experiments.organism_boundary.run import HORIZON
from experiments.streaming_body.run import LIMIT


NEW_SEEDS = (154, 155, 156, 157, 158, 159)
FORK_TICKS = range(20, HORIZON, 60)
PUSH_TICKS = 6
WINDOW_TICKS = 40
MIN_EFFECT_PIXELS = 1.
MATCH_PIXELS = 1.


def source_run(schedule, seed):
    world = varied_world(seed, "standard")
    patch = make_patch(schedule, "relief")
    forks = {}
    forces = []
    for tick in range(HORIZON):
        if tick in FORK_TICKS:
            forks[tick] = deepcopy((world, patch))
        force = patch.exchange(world.sense())
        forces.append(force)
        world.advance(force)
        if world.outside_balance_envelope():
            return forks, forces, world.tick
    return forks, forces, None


def observe_fork(initial, applied):
    """The observer sets force; the patch still sees vision and runs its own motor."""
    world, patch = deepcopy(initial)
    ticks = []
    before = snapshot(patch)
    first_exit = None
    for index, force in enumerate(applied):
        own_force = patch.exchange(world.sense())
        world.advance(force)
        frame = world.sense()
        work = snapshot(patch)
        pole = patch.channels[1]
        trend = pole.sensory_feedback.get(12)
        ticks.append(dict(
            tip_pixel=frame.tip_offset_pixel, pivot_pixel=frame.pivot_pixel,
            applied_force=force, generated_force=own_force,
            relief_spent=work["relief_link_renewal"]-before["relief_link_renewal"],
            feedback_packets=work["need_messages"]-before["need_messages"],
            pole_sensor_relief=max(0., pole.relief_baseline[12]-pole.relief_previous[12]),
            pole_forecast_relief=trend.relief if trend is not None else 0.,
            pole_published_feedback=pole.sent_need[12],
        ))
        if first_exit is None and world.outside_balance_envelope():
            first_exit = index+1
    return dict(first_exit_elapsed=first_exit, ticks=ticks,
                tip_strain=mean(abs(t["tip_pixel"]) for t in ticks[PUSH_TICKS:]),
                relief_spent=ticks[-1]["relief_spent"],
                feedback_packets=ticks[-1]["feedback_packets"])


def run_fork(tick, initial, waveform, verify_twin=False):
    pushes = list(waveform) + [0.]*(WINDOW_TICKS-len(waveform))
    delivered = observe_fork(initial, pushes)
    withheld = observe_fork(initial, [0.]*WINDOW_TICKS)
    if verify_twin:
        # An external actuator can reproduce this exact force history.
        # The observer's source label never enters the patch.
        assert observe_fork(initial, pushes) == delivered
    amount = sum(waveform)
    # Same net impulse through one externally applied sample, when the
    # magnitude remains within the existing actuator force envelope.
    external = observe_fork(initial, [amount]+[0.]*(WINDOW_TICKS-1)) if abs(amount) <= LIMIT else None
    counterpush = observe_fork(initial, [-force for force in pushes])
    benefit = withheld["tip_strain"]-delivered["tip_strain"]
    complete = delivered["first_exit_elapsed"] is None and withheld["first_exit_elapsed"] is None
    effect = "censored"
    if complete:
        effect = "helpful" if benefit >= MIN_EFFECT_PIXELS else (
            "harmful" if benefit <= -MIN_EFFECT_PIXELS else "small"
        )
    comparable_external = (external is not None and external["first_exit_elapsed"] is None
                           and abs(external["tip_strain"]-delivered["tip_strain"]) <= MATCH_PIXELS)
    return dict(tick=tick, waveform=waveform, delivered=delivered, withheld=withheld, external=external,
                counterpush=counterpush,
                complete=complete, effect=effect, benefit_pixel=benefit,
                comparable_external=comparable_external,
                exact_external_twin_checked=verify_twin)


def campaign():
    cases = []
    for seed, schedule in product((REFERENCE_SEED, *NEW_SEEDS), SCHEDULES):
        states, forces, exit_tick = source_run(schedule, seed)
        probes = [run_fork(tick, state, forces[tick:tick+PUSH_TICKS],
                           verify_twin=(seed == REFERENCE_SEED and tick == FORK_TICKS[0]))
                  for tick, state in states.items() if tick+WINDOW_TICKS <= len(forces)]
        cases.append(dict(seed=seed, schedule=schedule, source_exit_tick=exit_tick, forks=probes))
    return dict(cases=cases, push_ticks=PUSH_TICKS, window_ticks=WINDOW_TICKS,
                min_effect_pixels=MIN_EFFECT_PIXELS, external_match_pixels=MATCH_PIXELS)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(campaign(), separators=(",", ":"))+"\n", encoding="utf-8")
