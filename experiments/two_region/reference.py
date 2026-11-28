"""Two recurrent scalar regions with a shared update slot and delayed peer messages."""
import argparse
import json
import math
from pathlib import Path
import random


class Regions:
    def __init__(self, threshold=0.0):
        if not math.isfinite(threshold) or threshold < 0:
            raise ValueError("threshold must be finite and nonnegative")
        self.threshold = threshold
        self.state = [0., 0.]
        self.inbox = [0., 0.]
        self.request_evaluations = 0
        self.requests = 0
        self.updates = 0
        self.messages = 0

    def step(self, sample, tick, selected=None):
        drive = [sample[i] + 0.25 * self.inbox[i] for i in range(2)]
        if selected is None:
            request = [abs(drive[i] - self.state[i]) for i in range(2)]
            self.request_evaluations += 2
            self.requests += sum(value > self.threshold for value in request)
            if max(request) <= self.threshold:
                selected = ()
            elif request[0] == request[1]:
                selected = (tick % 2,)
            else:
                selected = (int(request[1] > request[0]),)
        for i in selected:
            self.state[i] = 0.5 * self.state[i] + 0.5 * math.tanh(drive[i])
            self.updates += 1
        for i in selected:
            self.inbox[1-i] = self.state[i]
            self.messages += 1
        return selected


def run(samples, schedule=None):
    regions = Regions()
    grants, history = [], []
    for tick, sample in enumerate(samples):
        plan = None if schedule is None else schedule[tick]
        selected = regions.step(sample, tick, plan)
        grants.append(selected)
        history.append(tuple(regions.state))
    return grants, history


def measure(samples, seed):
    dense = run(samples, [(0, 1)] * len(samples))[1]
    grants, local = run(samples)
    shuffled = grants.copy()
    random.Random(seed).shuffle(shuffled)
    # Preserve the same service ticks for the fixed baseline, including quiescence.
    alternate = []
    slot = 0
    for grant in grants:
        alternate.append((slot % 2,) if grant else ())
        slot += bool(grant)
    # Isolate whether observing the maintained state adds anything to input salience.
    sensory = []
    for tick, pair in enumerate(samples):
        dominant = tick % 2 if abs(pair[0]) == abs(pair[1]) else int(abs(pair[1]) > abs(pair[0]))
        sensory.append((dominant,) if grants[tick] else ())
    result = {}
    for name, plan in [('local', grants), ('fixed', alternate), ('shuffled', shuffled), ('input_only', sensory)]:
        states = local if name == 'local' else run(samples, plan)[1]
        error = sum((a-b)**2 for pair, ref in zip(states, dense) for a,b in zip(pair, ref))
        result[name] = dict(updates=sum(map(len, plan)), rmse=math.sqrt(error/(2*len(samples))),
                            grants=[sum(i in s for s in plan) for i in range(2)])
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    archive = json.loads((Path(__file__).resolve().parents[1]/"continuous_mailbox_trace.json").read_text())
    cases = []
    for episode in archive["runs"]:
        # One copy of each zero-delay trajectory, avoiding repeated policy traces.
        if episode["delay_ticks"] == 0 and episode["policy"] == "fifo":
            samples = [(e["observation"][0]/2.4, e["observation"][2]/math.radians(12))
                       for e in episode["events"]]
            cases.append((f"cartpole-{episode['seed']}", samples))
    for seed in range(6):
        rng = random.Random(seed)
        samples = []
        for tick in range(160):
            active = (tick//20 + seed) % 2
            phase = tick * 0.34
            pair = [0.05*math.sin(phase), 0.05*math.cos(phase)]
            pair[active] += 0.8*math.sin(phase) + rng.uniform(-0.05, 0.05)
            samples.append(pair)
        cases.append((f"alternating-{seed}", samples))
    output = {name: dict(ticks=len(samples), results=measure(samples, 900+i))
              for i,(name,samples) in enumerate(cases)}
    args.output.write_text(json.dumps(output, indent=2) + "\n")
    for name, case in output.items():
        print(name, *(round(case["results"][k]["rmse"], 6) for k in ("local","fixed","shuffled","input_only")))


if __name__ == "__main__":
    main()
