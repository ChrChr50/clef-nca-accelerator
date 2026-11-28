"""Observer-only tests of motion information across different lead-ins."""

import argparse
from copy import deepcopy
import heapq
import json
import math
from pathlib import Path

import numpy as np

from experiments.local_upkeep.events import EventPatch
from experiments.local_upkeep.retention import NEW_LAYOUTS, REFERENCE_LAYOUTS
from experiments.local_upkeep.run import graded_margin
from experiments.organism_boundary.run import Comparator, DT, Sensation
from experiments.streaming_body.run import Actuator


CONTEXTS = (0, -24, 24, -48, 48)
RATES = (-4, -1, 1, 4)
INTERVENTIONS = ("intact", "activity", "transport", "motor")
LEAD_FRAMES = 25
RETURN_FRAMES = 12
READOUT_DELAY = 2
RIDGE = .01


def lead_in(amplitude):
    for tick in range(LEAD_FRAMES):
        pulse = math.sin(math.pi*tick/(LEAD_FRAMES-1))
        yield Sensation(tick*DT, round(amplitude*pulse/2), round(amplitude*pulse))


def motion_history(rate):
    # Begin at the common pose, move away, then approach that same pose.
    offsets = [-rate*step for step in range(1, RETURN_FRAMES+1)]
    offsets.extend(-rate*step for step in range(RETURN_FRAMES-1, -1, -1))
    offsets.extend([0]*READOUT_DELAY)
    for index, offset in enumerate(offsets, LEAD_FRAMES):
        yield Sensation(index*DT, 0, offset)


def clear_transport(patch):
    # Clear both ends of each held transmission and remove only in-flight
    # messages. The next wake can publish current drive through ordinary rules.
    for site, peers in enumerate(patch.peers):
        patch.inbox[site] = dict.fromkeys(peers, (0., 0.))
        patch.sent[site] = [(0., 0.) for _ in peers]
    patch.batches = {
        time: remaining
        for time, events in patch.batches.items()
        if (remaining := [event for event in events if event[1] != "message"])
    }
    patch.queue = list(patch.batches)
    heapq.heapify(patch.queue)


def intervene(patch, arm):
    if arm == "activity":
        patch.activity[:] = [0.]*len(patch.activity)
    elif arm == "transport":
        clear_transport(patch)
    elif arm == "motor":
        patch.motor = Actuator()


def stimulus_trials(initial, contexts=CONTEXTS, interventions=INTERVENTIONS):
    rows = []
    for context in contexts:
        patch = deepcopy(initial)
        for sample in lead_in(context):
            patch.exchange(sample)
        for arm in interventions:
            fork = deepcopy(patch)
            intervene(fork, arm)
            for rate in RATES:
                trial = deepcopy(fork)
                forces = [trial.exchange(frame) for frame in motion_history(rate)]
                rows.append(dict(context=context, arm=arm, rate=rate,
                                 forces=forces, activity=trial.activity))
    return rows


def decode(rows, contexts=CONTEXTS):
    """Ridge observer trained on other lead-ins, with no route to the patch."""
    correct = {}
    for context in contexts:
        train = [row for row in rows if row["context"] != context]
        test = [row for row in rows if row["context"] == context]
        train_states = np.array([row["activity"] for row in train])
        test_states = np.array([row["activity"] for row in test])
        center = train_states.mean(axis=0)
        train_states -= center
        labels = np.array([[row["rate"] == rate for rate in RATES] for row in train], dtype=float)
        gram = train_states.T @ train_states + RIDGE*np.eye(train_states.shape[1])
        weights = np.linalg.solve(gram, train_states.T @ labels)
        prediction = np.argmax((test_states-center) @ weights, axis=1)
        expected_rates = [row["rate"] for row in test]
        predicted_rates = [RATES[index] for index in prediction]
        correct[context] = dict(
            decoded_correct=sum(p == e for p, e in zip(predicted_rates, expected_rates)),
            direction_correct=sum((p > 0) == (e > 0) for p, e in zip(predicted_rates, expected_rates)),
            magnitude_correct=sum(abs(p) == abs(e) for p, e in zip(predicted_rates, expected_rates)),
        )
    return correct


def summarize(rows, contexts=CONTEXTS, interventions=INTERVENTIONS):
    scores = {}
    for arm in interventions:
        group = [row for row in rows if row["arm"] == arm]
        decoded = decode(group, contexts)
        scores[arm] = {}
        for context in contexts:
            f = {row["rate"]: row["forces"][-1] for row in group if row["context"] == context}
            margin = graded_margin(f)
            scores[arm][context] = dict(margin_n=margin, resolved=margin >= .1,
                                        **decoded[context])
    return scores


def reflex_control(contexts=CONTEXTS):
    scores = {}
    for context in contexts:
        forces = {}
        for rate in RATES:
            comparator = Comparator(0, "reflex")
            for frame in lead_in(context):
                comparator.exchange(frame)
            for frame in motion_history(rate):
                forces[rate] = comparator.exchange(frame)
        scores[context] = dict(forces=forces, margin_n=graded_margin(forces))
    return scores


def campaign():
    trials = []
    for layout in REFERENCE_LAYOUTS + NEW_LAYOUTS:
        for schedule in ("clock", "arrival"):
            initial = EventPatch(layout, schedule, decay=0., renewal_rate=0., motor_debit=0.)
            rows = stimulus_trials(initial)
            trials.append(dict(layout=layout, schedule=schedule, trials=rows, scores=summarize(rows)))
    return dict(contexts=CONTEXTS, rates=RATES, readout_delay=READOUT_DELAY,
                ridge=RIDGE, reflex_control=reflex_control(), configurations=trials)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(campaign(), separators=(",", ":"))+"\n", encoding="utf-8")
