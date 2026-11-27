"""Live logical-time CartPole -> Avalon mailbox -> fidelity32 -> plant."""
import argparse
from contextlib import contextmanager
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from sw.cartpole.continuous import (CartPole, FixedControllerPort, FixedNCA,
    accepted_format, draws_for_action, load_tfjs_weights, seeded_initial_grid)


@contextmanager
def bus(vvp, sim):
    with subprocess.Popen([vvp, "-i", sim], stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE, text=True) as proc:
        def transact(op, addr=0, value=0):
            proc.stdin.write(f"{op} {addr:x} {value:x} f\n")
            proc.stdin.flush()
            reply = proc.stdout.readline()
            if not reply.startswith("DATA "):
                raise RuntimeError(f"unexpected RTL response {reply!r}")
            return int(reply.split()[1], 16)
        try:
            yield transact
        finally:
            proc.stdin.close()
            proc.wait(timeout=5)
        if proc.returncode:
            raise RuntimeError(f"vvp returned {proc.returncode}")


def episode(io, weights, fmt, seed, delay, policy, horizon):
    rng = np.random.RandomState(seed)
    plant = CartPole.reset(rng)
    controller = FixedControllerPort(FixedNCA(weights, fmt), seeded_initial_grid(seed ^ 0x5A17))
    io(1, 0x18, int(policy == "latest"))
    pending_result = None
    rows = []
    for tick in range(horizon):
        obs = plant.state.astype("<f4")
        row = dict(tick=tick, observation=obs.tolist())
        for i, word in enumerate(obs.view("<u4")):
            io(1, i * 4, int(word))
        io(1, 0x10, tick)
        if pending_result and pending_result[0] == tick:
            io(3, 0x48, pending_result[1])
            pending_result = None
        # Commit immediately after completion so admission precedes next dispatch.
        io(1, 0x14, 1)
        io(0, 0x40)  # allow the synchronous pull to complete
        if pending_result is None and io(0, 0x48):
            seq = io(0, 0x44)
            packet = io(4).to_bytes(16, "little")
            _, masks = draws_for_action(rng)
            result = controller.decide(np.frombuffer(packet, "<f4"), masks)
            row.update(consumed_seq=seq, grid_hash=result.state_sha256)
            if delay:
                pending_result = (tick + delay, result.action)
            else:
                io(3, 0x48, result.action)
        status = io(0, 0x1c)
        action = (status >> 3) & 1
        source = io(0, 0x20) if status & 32 else None
        _, _, terminal = plant.step(action)
        row.update(action=action, applied_seq=source, terminal=terminal)
        rows.append(row)
        if terminal:
            break
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model_dir", type=Path)
    parser.add_argument("--iverilog", default="iverilog")
    parser.add_argument("--vvp", default="vvp")
    args = parser.parse_args()
    archive = json.loads((ROOT / "experiments/continuous_mailbox_trace.json").read_text())
    blob = args.model_dir / "group1-shard1of1.bin"
    if hashlib.sha256(blob.read_bytes()).hexdigest() != archive["model_sha256"]:
        raise ValueError("wrong checkpoint")
    weights = load_tfjs_weights(args.model_dir / "model.json", blob)
    fmt = accepted_format()
    with tempfile.TemporaryDirectory() as directory:
        sim = Path(directory) / "sim"
        subprocess.run([args.iverilog, "-g2012", "-s", "tb", "-o", sim,
                        ROOT / "rtl/soc/nca_obs_mailbox.sv",
                        ROOT / "boards/de1_soc/clef_mailbox_smoke.sv",
                        ROOT / "tb/soc_mailbox/tb_avalon.sv"], check=True)
        for run in archive["runs"]:
            seed, delay, policy = (run[k] for k in ("seed", "delay_ticks", "policy"))
            with bus(args.vvp, sim) as io:
                rows = episode(io, weights, fmt, seed, delay, policy, archive["horizon_ticks"])
            expected = run["events"]
            if len(rows) != len(expected):
                raise AssertionError("episode length mismatch")
            for row, gold in zip(rows, expected):
                for key in set(row) | {"consumed_seq", "grid_hash"}:
                    if row.get(key) != gold.get(key):
                        raise AssertionError((seed, delay, policy, row["tick"], key))
            ages = [20*(r["tick"]-r["applied_seq"]) for r in rows if r["applied_seq"] is not None]
            print(seed, delay, policy, len(rows), "fall" if rows[-1]["terminal"] else "cap",
                  "max held-action age ms", max(ages), flush=True)


if __name__ == "__main__":
    main()
