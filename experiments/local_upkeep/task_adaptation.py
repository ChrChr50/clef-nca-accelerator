"""Fork a working patch into changed control tasks and pathway interventions."""

import argparse
from copy import deepcopy
from itertools import product
import json
from pathlib import Path

from experiments.local_upkeep.combine import varied_world
from experiments.local_upkeep.joint_retention import FORK_TICKS, readout, recovery
from experiments.local_upkeep.pathways import MOTOR_SITE
from experiments.local_upkeep.reachability import SCHEDULES
from experiments.local_upkeep.renewal_limits import limited_patch
from experiments.organism_boundary.run import HORIZON


SEED = 138
POLE_SENDER = 6
CONDITIONS = ("unchanged", "heavier_cart", "lighter_cart", "link_cut")
MAINTENANCE = ("normal", "renewal_cut", "gains_held")
MASS_MULTIPLIERS = {"heavier_cart": 1.5, "lighter_cart": .67}


def sever_link(mesh, sender, receiver):
    """Observer intervention. Deliver the cut after one link delay."""
    port = mesh.peers[sender].index(receiver)
    for ports in (mesh.peers, mesh.gain, mesh.sign, mesh.sent):
        ports[sender].pop(port)
    mesh.enqueue(mesh.time+5, (receiver, "message", (sender, (0., 0.))))


def perturb(world, patch, condition, maintenance):
    pole = patch.channels[1]
    local_sites = set(pole.peers[MOTOR_SITE])
    if maintenance == "renewal_cut":
        pole.renewal_cuts.update(local_sites)
    elif maintenance == "gains_held":
        pole.frozen_gain_sites.update(local_sites)
    if condition == "link_cut":
        sever_link(pole, POLE_SENDER, MOTOR_SITE)
    elif condition in MASS_MULTIPLIERS:
        world.plant.masscart *= MASS_MULTIPLIERS[condition]


def run(world, patch, capture=()):
    rows = []
    forks = {}
    while world.tick < HORIZON:
        if world.tick in capture:
            forks[world.tick] = deepcopy((world, patch))
        row = readout(patch, world.sense())
        pole = patch.channels[1]
        row["motor_drives"] = {peer: signal for peer, (signal, _) in pole.inbox[MOTOR_SITE].items()}
        row["local_gains"] = {sender: dict(zip(pole.peers[sender], pole.gain[sender], strict=True))
                              for sender in pole.peers[MOTOR_SITE]}
        world.advance(row["force"])
        rows.append(dict(state=world.plant.state.tolist(), **row))
        if world.outside_balance_envelope():
            return dict(first_exit_tick=world.tick, rows=rows), forks
    return dict(first_exit_tick=None, rows=rows), forks


def run_fork(snapshot):
    trials = []
    for condition, maintenance in product(CONDITIONS, MAINTENANCE):
        world, patch = deepcopy(snapshot)
        perturb(world, patch, condition, maintenance)
        run_result, _ = run(world, patch)
        trials.append(dict(condition=condition, maintenance=maintenance, **run_result))
    control = next(t["rows"] for t in trials
                   if t["condition"] == "unchanged" and t["maintenance"] == "normal")
    for trial in trials:
        trial.update(recovery(trial["rows"], control))
    return trials


def campaign():
    cases = []
    for schedule in SCHEDULES:
        control, forks = run(varied_world(SEED, "standard"), limited_patch(schedule, "gain_limit"),
                             FORK_TICKS)
        cases.append(dict(schedule=schedule, control=control,
                          forks=[dict(tick=tick, trials=run_fork(snapshot))
                                 for tick, snapshot in forks.items()]))
    return dict(seed=SEED, pole_link_cut=(POLE_SENDER, MOTOR_SITE), mass_multipliers=MASS_MULTIPLIERS,
                cases=cases)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(campaign(), separators=(",", ":"))+"\n", encoding="utf-8")
