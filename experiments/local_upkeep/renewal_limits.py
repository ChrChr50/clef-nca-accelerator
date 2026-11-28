"""Compare local gain and renewal-budget limits with ordinary actuation cost."""

import argparse
from itertools import product
import json
from pathlib import Path

from experiments.local_upkeep.combine import CONTEXTS, CombiningPatch, varied_world
from experiments.local_upkeep.joint_retention import REFERENCE_SEED
from experiments.local_upkeep.reachability import SCHEDULES, live
from experiments.local_upkeep.renewal_cost import controller, observe_live, observe_replay
from experiments.organism_boundary.run import Comparator


EVALUATION_SEEDS = (136, 137, 138, 139, 140, 141)
ARMS = {
    "ordinary": (False, False),
    "gain_limit": (True, False),
    "reserve_limit": (False, True),
    "both": (True, True),
}
RESERVE_FLOOR = .20
RENEWAL_FRACTION = .10


def limited_patch(schedule, arm):
    cap_gain, guard_reserve = ARMS[arm]
    patch = CombiningPatch(schedule, "normal", "linear", (-1, -1))
    for channel in patch.channels:
        if cap_gain:
            channel.gain_budget = [sum(gains) for gains in channel.gain]
        if guard_reserve:
            channel.renewal_budget = (RESERVE_FLOOR, RENEWAL_FRACTION)
    return patch


def reference_comparison(schedule):
    starts = {arm: observe_live(limited_patch(schedule, arm),
                                varied_world(REFERENCE_SEED, "standard")) for arm in ARMS}
    starts["frozen"] = observe_live(controller(schedule, "freeze_waive"),
                                    varied_world(REFERENCE_SEED, "standard"))
    matched = {}
    for source in ("ordinary", "frozen"):
        samples = starts[source][1]
        matched[source] = {arm: observe_replay(limited_patch(schedule, arm), samples)
                           for arm in ARMS}
        matched[source]["frozen"] = observe_replay(controller(schedule, "freeze_waive"), samples)
    return dict(schedule=schedule, live={arm: run for arm, (run, _) in starts.items()},
                matched=matched)


def evaluation():
    rows = []
    for seed, context, schedule, arm in product(EVALUATION_SEEDS, CONTEXTS, SCHEDULES, ARMS):
        patch = limited_patch(schedule, arm)
        result = live(patch, seed, world=varied_world(seed, context))
        rows.append(dict(seed=seed, context=context, schedule=schedule, arm=arm, **result,
                         visits=sum(channel.visits for channel in patch.channels),
                         messages=sum(channel.messages for channel in patch.channels),
                         reserve=[channel.reserve[7] for channel in patch.channels],
                         motor_renewal_spent=[channel.motor_upkeep_spent for channel in patch.channels]))
    return rows


def probe_successes(rows):
    """Exploratory matched output ablations on horizon-reaching runs."""
    results = []
    for original in rows:
        if original["first_exit_tick"] is not None:
            continue
        seed, context, schedule, arm = (original[key] for key in
                                       ("seed", "context", "schedule", "arm"))
        patch = limited_patch(schedule, arm)
        baseline, _ = observe_live(patch, varied_world(seed, context))
        frozen = live(controller(schedule, "freeze_waive"), seed, world=varied_world(seed, context))
        muted = {}
        for index, cue in enumerate(("cart", "pole")):
            patch = limited_patch(schedule, arm)
            patch.mute = index
            muted[cue] = live(patch, seed, world=varied_world(seed, context))
        results.append(dict(seed=seed, context=context, schedule=schedule, arm=arm,
                            verified_exit=baseline["first_exit_tick"],
                            final_gain_change=baseline["rows"][-1]["gain_change"],
                            frozen=frozen, muted=muted))
    return results


def campaign():
    rows = evaluation()
    return dict(
        arms=ARMS, reserve_floor=RESERVE_FLOOR, renewal_fraction=RENEWAL_FRACTION,
        reference_seed=REFERENCE_SEED, evaluation_seeds=EVALUATION_SEEDS,
        reference=[reference_comparison(schedule) for schedule in SCHEDULES],
        evaluation=rows, success_probes=probe_successes(rows),
        reflex=[dict(seed=seed, context=context,
                     **live(Comparator(seed, "reflex"), seed, world=varied_world(seed, context)))
                for seed, context in product(EVALUATION_SEEDS, CONTEXTS)],
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(campaign(), separators=(",", ":"))+"\n", encoding="utf-8")
