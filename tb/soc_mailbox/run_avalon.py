"""Exercise the board driver against the Avalon-MM RTL through Icarus."""
import argparse
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "boards/de1_soc"))
from mailbox_smoke import exercise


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
            def transact(op, addr, value=0, lanes=15):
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
                exercise(read, write, False)
                exercise(read, write, True)
                transact(1, 0, 7, 3)
                assert read(0x4c) == 1
                write(0x4c, 1)
                write(0x14, 1)
                assert read(0x4c) == 1 and read(0x1c) & 0x17 == 0
            finally:
                proc.stdin.close()
                proc.wait(timeout=5)
            if proc.returncode:
                raise RuntimeError(f"vvp exited {proc.returncode}")
    print("PASS driver/RTL FIFO, latest, partial write and incomplete commit")


if __name__ == "__main__":
    main()
