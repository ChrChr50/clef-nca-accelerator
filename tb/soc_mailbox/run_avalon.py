"""Exercise the board driver against the Avalon-MM RTL through Icarus."""
import argparse
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "boards/de1_soc"))
from mailbox_smoke import exercise, read_publication
import time


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--iverilog", default="iverilog")
    parser.add_argument("--vvp", default="vvp")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as path:
        sim = Path(path) / "sim"
        subprocess.run([args.iverilog, "-g2012", "-s", "tb", "-o", sim,
                        ROOT / "rtl/soc/nca_obs_mailbox.sv",
                        ROOT / "boards/de1_soc/clef_mailbox_smoke.sv",
                        ROOT / "tb/soc_mailbox/tb_avalon.sv"], check=True)
        with subprocess.Popen([args.vvp, "-i", sim], stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE, text=True) as proc:
            cycles = 0

            def transact(op, addr, value=0, lanes=15):
                nonlocal cycles
                cycles += 1
                proc.stdin.write(f"{op} {addr:x} {value:x} {lanes:x}\n")
                proc.stdin.flush()
                line = proc.stdout.readline()
                if not line.startswith("DATA "):
                    raise RuntimeError(f"unexpected simulator response {line!r}")
                return int(line.split()[1], 16)

            def read(addr):
                return transact(0, addr)

            def write(addr, value):
                transact(1, addr, value)
                read(0x40)

            try:
                applied_actions = []
                def apply_to_test_latch(action):
                    applied_actions.append(action)
                    return time.monotonic_ns()
                for latest in (False, True):
                    reports = exercise(read, write, latest, apply_to_test_latch)
                    assert all(r["sample_to_observed_ns"] + r["observed_to_applied_ns"]
                               == r["sample_to_applied_ns"] for r in reports)
                assert len(applied_actions) == 5

                write(0x18, 0)
                enqueue = {}
                before = [read(a) for a in (0x68, 0x70, 0x74)]
                for seq in range(6):
                    for i in range(5):
                        write(4*i, seq)
                    enqueue[seq] = cycles
                    write(0x14, 1)
                dispatch = enqueue[0] + 1
                for seq in range(5):
                    ready = cycles
                    write(0x48, 1)
                    tag, _, stamps = read_publication(read)
                    assert tag == seq and stamps == [enqueue[seq], dispatch, ready], stamps
                    print(f"seq {seq}: queue {dispatch-enqueue[seq]}, service {ready-dispatch} cycles")
                    dispatch = ready + 1
                after = [read(a) for a in (0x68, 0x70, 0x74)]
                assert [b-a for a,b in zip(before,after)] == [5,1,5]
                malformed = read(0x78)
                transact(1, 0, 7, 3)
                assert read(0x4c) == 1
                write(0x4c, 1)
                write(0x14, 1)
                assert read(0x4c) == 1 and read(0x1c) & 0x17 == 0
                assert read(0x78) == malformed + 2
            finally:
                proc.stdin.close()
                proc.wait(timeout=5)
            if proc.returncode:
                raise RuntimeError(f"vvp exited {proc.returncode}")
    print("PASS driver/RTL FIFO, latest, partial write and incomplete commit")


if __name__ == "__main__":
    main()
