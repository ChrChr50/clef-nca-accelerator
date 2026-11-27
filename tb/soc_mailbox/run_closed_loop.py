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
    dispatch_index = 0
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
            service_ticks = delay[dispatch_index] if isinstance(delay, list) else delay
            dispatch_index += 1
            if service_ticks:
                pending_result = (tick + service_ticks, result.action)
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


def sweep(sim, args, weights, fmt, digest):
    horizon = 150
    seeds = [10, 11, 12, 13, 14, 15]
    runs = []
    for seed in seeds:
        # Balanced pairs give exactly the fixed-40-ms mean per complete pair.
        jitter_rng = np.random.RandomState(seed ^ 0x77A0)
        jitter = []
        for _ in range(horizon // 2):
            jitter.extend([1, 3] if jitter_rng.randint(2) else [3, 1])
        for profile, delay in (("fixed20", 1), ("fixed40", 2), ("paired20_60", jitter)):
            for policy in ("fifo", "latest"):
                with bus(args.vvp, sim) as io:
                    rows = episode(io, weights, fmt, seed, delay, policy, horizon)
                    accepted, overwritten, rejected, published = [
                        io(0, addr) for addr in (0x68, 0x6c, 0x70, 0x74)]
                ticks = len(rows)
                dispatched = sum("consumed_seq" in r for r in rows)
                sources = [r["applied_seq"] for r in rows if r["applied_seq"] is not None]
                if accepted + rejected != ticks or published != len(set(sources)):
                    raise AssertionError("admission or publication accounting mismatch")
                if not (0 <= accepted - overwritten - dispatched <= 4
                        and 0 <= dispatched - published <= 1):
                    raise AssertionError("pending or in-flight accounting mismatch")
                ages = [20 * (r["tick"] - r["applied_seq"]) for r in rows
                        if r["applied_seq"] is not None]
                runs.append(dict(seed=seed, profile=profile, policy=policy, ticks=ticks,
                                 fell=rows[-1]["terminal"], accepted=accepted,
                                 overwritten=overwritten, rejected=rejected, published=published,
                                 held_age_p95_ms=float(np.percentile(ages, 95)) if ages else None,
                                 held_age_max_ms=max(ages, default=None)))
            print(seed, profile, [r["ticks"] for r in runs[-2:]], flush=True)
    report = dict(horizon_ticks=horizon, tick_ms=20, model_sha256=digest,
                  arithmetic=fmt.name, runs=runs)
    args.sweep_output.write_text(json.dumps(report, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model_dir", type=Path)
    parser.add_argument("--iverilog", default="iverilog")
    parser.add_argument("--vvp", default="vvp")
    parser.add_argument("--sweep-output", type=Path, help="run the extended paired experiment and save JSON")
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
        if args.sweep_output:
            sweep(sim, args, weights, fmt, archive["model_sha256"])
            return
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
