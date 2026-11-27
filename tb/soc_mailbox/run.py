"""Replay the committed closed-loop software traces through the RTL peripheral."""
import argparse
import json
from pathlib import Path
import struct
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]


def packet(row):
    return struct.pack("<4f", *row["observation"])[::-1].hex()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--iverilog", default="iverilog")
    parser.add_argument("--vvp", default="vvp")
    args = parser.parse_args()
    trace = json.loads((ROOT / "experiments/continuous_mailbox_trace.json").read_text())
    lines = []
    for run_id, run in enumerate(trace["runs"]):
        snapshots = {}
        for row in run["events"]:
            seq = row["sample_seq"]
            snapshots[seq] = packet(row)
            consumed = row.get("consumed_seq", -1)
            lost = row.get("rejected_seq", row.get("overwritten_seq", -1))
            applied = row["applied_seq"]
            fields = (run_id, row["tick"], int(run["policy"] == "latest"), seq,
                      snapshots[seq], consumed, snapshots.get(consumed, "0"), lost, row.get("ready_tick", -1), row.get("decision", -1),
                      -1 if applied is None else applied, row["action"])
            lines.append(" ".join(map(str, fields)))
    with tempfile.TemporaryDirectory() as directory:
        dest = Path(directory)
        (dest / "vectors").write_text("\n".join(lines) + "\n")
        subprocess.run([args.iverilog, "-g2012", "-s", "tb", "-o", "sim",
                        ROOT / "rtl/soc/nca_obs_mailbox.sv", ROOT / "tb/soc_mailbox/tb.sv"],
                       cwd=dest, check=True)
        subprocess.run([args.vvp, "sim", "+vectors=vectors"], cwd=dest, check=True)
    print(f"Checked {len(trace['runs'])} runs and {len(lines)} plant ticks")


if __name__ == "__main__":
    main()
