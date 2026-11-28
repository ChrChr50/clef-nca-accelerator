"""Compare synthetic motion performance with live and replayed CartPole."""

import argparse
from copy import deepcopy
from dataclasses import replace
import json
from pathlib import Path
from statistics import median

from experiments.local_upkeep.events import EventPatch
from experiments.local_upkeep.retention import DECAY, RENEWAL_RATE
from experiments.organism_boundary.run import Comparator, HORIZON, World


LAYOUT = 23
SCHEDULE = "clock"
SEEDS = (13, 103, 14, 104, 105, 106)
SWITCH_TICKS = (10, 30, 50, 70)
VIEWS = ("both", "pivot_only", "tip_only")
CONTROLS = {
    "fixed_gains": dict(fixed_gains=True),
    "free_motor": dict(free_motor=True),
    "protected": dict(fixed_gains=True, free_motor=True),
}
ACTIVE_FORCE = .5
WINDOW = 20
MAX_LAG = 10


def pair(seed, *, fixed_gains=False, free_motor=False):
    patch = EventPatch(LAYOUT, SCHEDULE, decay=0. if fixed_gains else DECAY,
                       renewal_rate=0. if fixed_gains else RENEWAL_RATE,
                       motor_debit=0. if free_motor else .02)
    return patch, Comparator(seed, "reflex")


def live(seed, driver, switch_tick=None, **controls):
    patch, reflex = pair(seed, **controls)
    world = World(seed)
    frames = []
    for tick in range(HORIZON):
        sample = world.sense()
        if driver == "patch" and tick == switch_tick:
            # Keep actual force and the queued command intact at takeover.
            reflex.motor = deepcopy(patch.motor)
        use_patch = driver == "patch" and (switch_tick is None or tick < switch_tick)
        active = patch if use_patch else reflex
        force = active.exchange(sample)
        if active is patch and switch_tick is not None:
            reflex.exchange(sample)  # Warm its visual history in parallel.
        frames.append((sample, force))
        world.advance(force)
        if world.outside_balance_envelope():
            return frames, tick+1
    return frames, None


def replay(seed, frames, view, **controls):
    patch, reflex = pair(seed, **controls)
    initial = frames[0][0]
    measurements = []
    for sample, _ in frames:
        if view == "pivot_only":
            sample = replace(sample, tip_offset_pixel=initial.tip_offset_pixel)
        elif view == "tip_only":
            sample = replace(sample, pivot_pixel=initial.pivot_pixel)
        patch_force = patch.exchange(sample)
        reflex_force = reflex.exchange(sample)
        measurements.append(dict(
            patch_force=patch_force, reflex_force=reflex_force,
            patch_target=patch.motor.commands[-1], reflex_target=reflex.motor.commands[-1],
            motor_activity=patch.activity[7], motor_reserve=patch.reserve[7],
        ))
    return measurements


def agreement(patch, reflex, indices):
    active = [i for i in indices if abs(reflex[i]) >= ACTIVE_FORCE]
    return dict(
        reference_active=len(active),
        opposite=sum(patch[i]*reflex[i] < 0 and abs(patch[i]) >= ACTIVE_FORCE for i in active),
        weak=sum(abs(patch[i]) < ACTIVE_FORCE for i in active),
        same=sum(patch[i]*reflex[i] > 0 and abs(patch[i]) >= ACTIVE_FORCE for i in active),
        magnitude_ratio=median(abs(patch[i]/reflex[i]) for i in active) if active else None,
    )


def compare(source, horizon):
    reference = [row["reflex_force"] for row in source["normal"]["both"]]
    start = max(0, horizon-WINDOW)
    # Use the same reference ticks for every lag and stay within the
    # measured interval. Increasing lag credits the patch for later action.
    alignment = range(max(0, horizon-2*WINDOW), max(0, horizon-MAX_LAG))
    views = {**source["normal"], **source["controls"]}
    result = {}
    for name, rows in views.items():
        patch = [row["patch_force"] for row in rows]
        target = [row["patch_target"] for row in rows]
        reflex_target = [row["reflex_target"] for row in source["normal"]["both"]]
        result[name] = dict(
            early=agreement(patch, reference, range(min(WINDOW, horizon))),
            late=agreement(patch, reference, range(start, horizon)),
            late_target=agreement(target, reflex_target, range(start, horizon)),
            lag_matches=[agreement(patch[lag:], reference, alignment)["same"]
                         for lag in range(MAX_LAG+1)],
            lag_reference_active=sum(abs(reference[i]) >= ACTIVE_FORCE for i in alignment),
        )
    return result


def campaign():
    cases = []
    for seed in SEEDS:
        sources = {}
        for driver in ("patch", "reflex"):
            frames, first_exit = live(seed, driver)
            sources[driver] = dict(
                first_exit_tick=first_exit,
                frames=[dict(time=s.time, pivot_pixel=s.pivot_pixel,
                             tip_offset_pixel=s.tip_offset_pixel, force=f) for s, f in frames],
                normal={view: replay(seed, frames, view) for view in VIEWS},
                controls={name: replay(seed, frames, "both", **controls)
                          for name, controls in CONTROLS.items()},
            )
        horizon = min(len(source["frames"]) for source in sources.values())
        for source in sources.values():
            source["comparison"] = compare(source, horizon)
        interventions = {}
        for tick in SWITCH_TICKS:
            frames, first_exit = live(seed, "patch", switch_tick=tick)
            interventions[tick] = dict(first_exit_tick=first_exit,
                                       forces=[force for _, force in frames])
        live_controls = {}
        for name, controls in CONTROLS.items():
            _, first_exit = live(seed, "patch", **controls)
            live_controls[name] = first_exit
        cases.append(dict(seed=seed, comparison_ticks=horizon, sources=sources,
                          interventions=interventions, live_controls=live_controls))
    return dict(layout=LAYOUT, schedule=SCHEDULE, switch_ticks=SWITCH_TICKS, cases=cases)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(campaign(), separators=(",", ":"))+"\n", encoding="utf-8")
