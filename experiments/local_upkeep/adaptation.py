"""Matched comparison of a local adaptation state and static feedback."""

import argparse
import json
from pathlib import Path

from experiments.local_upkeep.context import CONTEXTS, reflex_control, stimulus_trials, summarize
from experiments.local_upkeep.events import EventPatch
from experiments.local_upkeep.retention import DECAY, RENEWAL_RATE
from experiments.local_upkeep.renewal import run_live


REFERENCE_LAYOUTS = (9, 10, 18)
EVALUATION_LAYOUTS = (20, 21, 22, 23)
EVALUATION_CONTEXTS = (-36, -18, 12, 30, 42)
WORLD_SEEDS = (13, 103)
LAWS = {"original": None, "instant": 0., "slow": 50.}


def replay(initial, contexts):
    trials = stimulus_trials(initial, contexts, ("intact",))
    scores = summarize(trials, contexts, ("intact",))["intact"]
    return dict(trials=trials, scores=scores)


def campaign():
    configurations = []
    for layout in REFERENCE_LAYOUTS + EVALUATION_LAYOUTS:
        for schedule in ("clock", "arrival"):
            for law, timescale in LAWS.items():
                protected = EventPatch(layout, schedule, adaptation_ms=timescale,
                                       decay=0., renewal_rate=0., motor_debit=0.)
                normal = EventPatch(layout, schedule, adaptation_ms=timescale,
                                    decay=DECAY, renewal_rate=RENEWAL_RATE)
                live = {seed: dict(protected=run_live(protected, seed), normal=run_live(normal, seed))
                        for seed in WORLD_SEEDS}
                configurations.append(dict(layout=layout, schedule=schedule, law=law,
                                           reference=replay(protected, CONTEXTS),
                                           evaluation=replay(protected, EVALUATION_CONTEXTS),
                                           live=live))
    return dict(timescales_ms=LAWS, evaluation_layouts=EVALUATION_LAYOUTS,
                evaluation_contexts=EVALUATION_CONTEXTS, world_seeds=WORLD_SEEDS,
                reflex_control=reflex_control(EVALUATION_CONTEXTS), configurations=configurations)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(campaign(), separators=(",", ":"))+"\n", encoding="utf-8")
