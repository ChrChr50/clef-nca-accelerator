"""Intervention assay on nine interchangeable cells in a closed sensorimotor loop."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import numpy as np


class Mesh:
    def __init__(self, seed):
        ids = np.arange(9)
        self.adj = ((abs(ids[:, None]//3-ids//3) + abs(ids[:, None]%3-ids%3)) == 1)
        self.w = np.random.default_rng(seed).uniform(.18, .36, (9, 9)) * self.adj
        self.x = np.zeros(9)
        self.live = np.ones(9, dtype=bool)
        self.block = np.zeros((9, 9), dtype=bool)

    def step(self, sensor, frozen=False):
        # Row i sends to column j. Maintenance can be blocked independently of signalling.
        signals = self.x[:, None] * self.w
        incoming = signals.sum(axis=0)
        support = (abs(signals) * ~self.block).sum(axis=0)
        x = np.tanh(.65 * self.x + incoming)
        x[3] = np.tanh(.65*self.x[3] + incoming[3] + sensor)
        x *= self.live
        if not frozen:
            # Incoming traffic supplies the condition for maintaining outgoing gain.
            gain = np.minimum(support, 1)[:, None] * (.1 + abs(x)[None, :])
            self.w = np.clip(.985*self.w + .025*gain, 0, .65) * self.adj
            self.w *= self.live[:, None] & self.live[None, :]
        self.x = x
        return float(x[5])

    def lesion(self, pair):
        self.live[list(pair)] = False
        self.x[list(pair)] = 0
        self.w *= self.live[:, None] & self.live[None, :]


def reach(mesh, target, frozen=False):
    # The visible target error changes as the body moves. Then vision goes dark.
    position = 0.
    for tick in range(20):
        sensor = target-position if tick < 9 else 0.
        action = mesh.step(sensor, frozen)
        position += .045 * action
    return target * position


def assay(mesh, frozen=False):
    # Independent opposite-cue probes; a constant action cannot pass both.
    return float(np.mean([reach(deepcopy(mesh), t, frozen) for t in (-1, 1)]))


def trial(seed):
    mesh = Mesh(seed)
    initial_fixed = assay(mesh, True)
    for _ in range(8):
        reach(mesh, 1)
        reach(mesh, -1)
    # External functional localization: rank ablation cost using a calibration copy.
    eligible = [i for i in range(9) if i not in (3, 5)]
    pairs = [(i,j) for i in eligible for j in eligible if i<j and mesh.adj[i,j]]
    def lesion_score(pair):
        probe = deepcopy(mesh)
        probe.lesion(pair)
        return assay(probe)
    pair = min(pairs, key=lesion_score)
    def maintain(probe, frozen=False):
        for _ in range(3):
            reach(probe, 1, frozen)
            reach(probe, -1, frozen)
    baseline = deepcopy(mesh)
    maintain(baseline)
    cuts = []
    for i,j in (pair, pair[::-1]):
        cut = deepcopy(mesh)
        cut.block[i,j] = True
        maintain(cut)
        cuts.append(dict(source=i, recipient=j,
                         outgoing_gain_change=float(cut.w[j].sum()-baseline.w[j].sum()),
                         reach_change=assay(cut)-assay(baseline)))
    damaged = deepcopy(mesh)
    damaged.lesion(pair)
    fixed = deepcopy(damaged)
    immediate = assay(damaged)
    maintain(damaged)
    maintain(fixed, True)
    return dict(seed=seed, pair=pair, initial_fixed=initial_fixed,
                mean_edge_gain=float(mesh.w[mesh.adj].mean()),
                negative_cue_signed_reach=reach(deepcopy(mesh), -1),
                positive_cue_signed_reach=reach(deepcopy(mesh), 1),
                prelesion=assay(mesh), intact=assay(baseline), immediate=immediate,
                adaptive=assay(damaged), frozen=assay(fixed, True), cuts=cuts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    runs = [trial(s) for s in range(8)]
    args.output.write_text(json.dumps(runs, indent=2)+"\n")
    for k in ("intact","immediate","adaptive","frozen"):
        print(k, np.mean([r[k] for r in runs]))
    print("directional effects", [[round(np.mean([r["cuts"][d][k] for r in runs]),5)
          for k in ("outgoing_gain_change","reach_change")] for d in (0,1)])
