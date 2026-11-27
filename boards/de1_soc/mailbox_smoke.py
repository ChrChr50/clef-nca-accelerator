"""DE1-SoC Linux polling smoke test. Pass the dedicated peripheral UIO device."""
import argparse
from contextlib import contextmanager
import ctypes
import mmap

from pathlib import Path
import time

IDENTITY = 0x434C5301


@contextmanager
def uio_words(device):
    path = Path(device).resolve()
    info = Path("/sys/class/uio") / path.name / "maps/map0"
    size = int((info / "size").read_text().strip(), 0)
    offset = int((info / "offset").read_text().strip(), 0)
    if offset % 4 or size < offset + 128:
        raise ValueError("UIO map0 must cover the aligned 128-byte component")
    with path.open("r+b", buffering=0) as fd:
        with mmap.mmap(fd.fileno(), size, flags=mmap.MAP_SHARED,
                       prot=mmap.PROT_READ | mmap.PROT_WRITE) as page:
            def read(addr):
                return ctypes.c_uint32.from_buffer(page, offset + addr).value

            def write(addr, value):
                ctypes.c_uint32.from_buffer(page, offset + addr).value = value
                read(0x40)  # same Device-memory peripheral readback drains the write

            yield read, write


def exercise(read, write, latest):
    def check(condition, message):
        if not condition:
            raise RuntimeError(message)

    def wait_for(predicate, description):
        deadline = time.monotonic() + 2
        while not predicate():
            if time.monotonic() >= deadline:
                raise TimeoutError(description)

    def submit(seq):
        words = [0x3f800000, 0x40000000, 0xbf800000, seq * 3]
        for index, word in enumerate(words):
            write(index * 4, word)
        write(0x10, seq)
        write(0x14, 1)
        return sum(bin(x).count("1") for x in [seq, *words]) % 2

    check(read(0x40) == IDENTITY, "unexpected peripheral identity")
    check(read(0x1c) & 0x17 == 0, "mailbox must be idle and empty")
    check(read(0x4c) == 0, "clear prior staging fault before smoke")
    write(0x18, int(latest))
    check(read(0x18) == latest, "mode write failed")
    losses = read(0x28)
    actions = {}
    for seq in (101, 102, 103):
        actions[seq] = submit(seq)
        if seq == 101:
            wait_for(lambda: read(0x48) and read(0x44) == seq, "first dispatch")
    check(read(0x28) == (losses + int(latest)) % 2**32, "loss count")
    if latest:
        check(read(0x24) == 102, "overwritten sequence")
    for seq in ([101, 103] if latest else [101, 102, 103]):
        wait_for(lambda: read(0x48) and read(0x44) == seq, "dispatch order")
        write(0x48, 1)
        wait_for(lambda: read(0x1c) & 32 and read(0x20) == seq, "publication")
        check((read(0x1c) >> 3) & 1 == actions[seq], "action payload")
    check(read(0x4c) == 0, "staging fault")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("device", help="dedicated /dev/uioN for this component")
    args = parser.parse_args()
    with uio_words(args.device) as access:
        for latest in (False, True):
            exercise(*access, latest)
    print("PASS FIFO and latest-pending")
