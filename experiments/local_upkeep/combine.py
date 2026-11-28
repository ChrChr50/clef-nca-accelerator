"""Local gain sharing and output ablations on varied live CartPole starts."""

import argparse
from itertools import product
import json
from pathlib import Path

from experiments.local_upkeep.parallel_paths import MOTOR_LINK_CONTROL, ParallelPatch
from experiments.local_upkeep.reachability import REGIMES, SCHEDULES, live, routed_patch, select
from experiments.organism_boundary.run import Comparator, World


DEVELOPMENT_SEEDS = (120, 123, 124)
EVALUATION_SEEDS = (130, 131, 132, 133, 134, 135)
CONTEXTS = {
    "standard": (0., 0., 0., 0.),
    "cart": (.45, .35, 0., 0.),
    "pole": (0., 0., .06, .2),
    "combined": (.45, .35, -.06, -.2),
}
LAWS = ("linear", "normalized")


class CombiningPatch(ParallelPatch):
    def __init__(self, schedule, regime, law, signs, mute=None):
        super().__init__(schedule, regime, "separate", signs)
        self.law = law
        self.mute = mute

    def combine(self, targets):
        total = sum(map(abs, targets))
        if self.law == "normalized" and total:
            # Both paths keep at least a quarter of the local gain.
            weights = tuple(.25+.5*abs(target)/total for target in targets)
        else:
            weights = (.5, .5)
        return sum(sign*weight*target for index, (sign, weight, target) in
                   enumerate(zip(self.mask, weights, targets, strict=True)) if index != self.mute)


def varied_world(seed, context):
    world = World(seed)
    direction = 1 if seed % 2 else -1
    for index, offset in enumerate(CONTEXTS[context]):
        world.plant.state[index] += direction*offset
    return world


def make_controller(seed, schedule, regime, law, signs=None, mute=None):
    if law == "reflex":
        return Comparator(seed, "reflex")
    if law == "motor_links":
        return routed_patch(schedule, regime, MOTOR_LINK_CONTROL)
    if law == "tip_only":
        return ParallelPatch(schedule, regime, "separate", (0, -1))
    return CombiningPatch(schedule, regime, law, signs, mute)


def run_trials(law, signs, seeds, regimes=REGIMES, schedules=SCHEDULES, mute=None):
    trials = []
    for seed, schedule, regime, context in product(seeds, schedules, regimes, CONTEXTS):
        world = varied_world(seed, context)
        controller = make_controller(seed, schedule, regime, law, signs, mute)
        initial = world.plant.state.tolist()
        result = live(controller, seed, world=world)
        if law != "reflex":
            channels = controller.channels if isinstance(controller, ParallelPatch) else (controller,)
            result.update(visits=sum(channel.visits for channel in channels),
                          messages=sum(channel.messages for channel in channels))
        trials.append(dict(seed=seed, schedule=schedule, regime=regime, context=context,
                           initial=initial, **result))
    return trials


def campaign():
    development = {law: [
        dict(mask=signs, live=run_trials(law, signs, DEVELOPMENT_SEEDS, ("normal",)))
        for signs in product((-1, 1), repeat=2)
    ] for law in LAWS}
    selected = {law: select(rows, "normal") for law, rows in development.items()}
    evaluation = {law: run_trials(law, selected.get(law), EVALUATION_SEEDS)
                  for law in (*LAWS, "motor_links", "tip_only")}
    ablations = {law: {
        cue: run_trials(law, selected[law], EVALUATION_SEEDS, mute=index)
        for index, cue in enumerate(("cart", "pole"))
    } for law in LAWS}
    return dict(contexts=CONTEXTS, development_seeds=DEVELOPMENT_SEEDS,
                evaluation_seeds=EVALUATION_SEEDS, development=development, selected=selected,
                evaluation=evaluation, ablations=ablations,
                reflex=run_trials("reflex", None, EVALUATION_SEEDS, ("normal",), ("clock",)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(campaign(), separators=(",", ":"))+"\n", encoding="utf-8")
