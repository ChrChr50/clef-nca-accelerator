"""DE1-SoC Linux polling smoke test. Pass the dedicated peripheral UIO device."""
import argparse
from contextlib import contextmanager
import ctypes
import json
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


def read_publication(read):
    """Use the publication counter to guard all words, including repeated sequences."""
    deadline = time.monotonic() + 2
    while time.monotonic() < deadline:
        version = read(0x74)
        status = read(0x1c)
        seq = read(0x20)
        stamps = [read(a) | (read(a + 4) << 32) for a in (0x50, 0x58, 0x60)]
        if version == read(0x74) and status & 32:
            return seq, (status >> 3) & 1, stamps
    raise TimeoutError("stable publication")


def exercise(read, write, latest, apply_action=None):
    samples = {}
    reports = []
    def check(condition, message):
        if not condition:
            raise RuntimeError(message)

    def wait_for(predicate, description):
        deadline = time.monotonic() + 2
        while not predicate():
            if time.monotonic() >= deadline:
                raise TimeoutError(description)

    def submit(seq):
        samples[seq] = time.monotonic_ns()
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
    check(read(0x7c) == 1, "timing extension required")
    before = [read(a) for a in (0x68, 0x6c, 0x70, 0x74)]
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
        observed = time.monotonic_ns()
        tag, action, (enqueue, dispatch, ready) = read_publication(read)
        check((tag, action) == (seq, actions[seq]), "action payload")
        record = dict(seq=seq, enqueue_cycle=enqueue, dispatch_cycle=dispatch,
                      ready_cycle=ready, queue_cycles=(dispatch-enqueue) % 2**64,
                      service_cycles=(ready-dispatch) % 2**64,
                      sample_to_observed_ns=observed-samples[seq])
        if apply_action is not None:
            # The consumer returns its monotonic timestamp of actual application.
            applied = apply_action(action)
            record.update(sample_to_applied_ns=applied-samples[seq],
                          observed_to_applied_ns=applied-observed)
        reports.append(record)
    after = [read(a) for a in (0x68, 0x6c, 0x70, 0x74)]
    check([(b-a) % 2**32 for a, b in zip(before, after)] ==
          [3, int(latest), 0, len(reports)], "telemetry counters")
    check(read(0x4c) == 0, "staging fault")
    return reports


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("device", help="dedicated /dev/uioN for this component")
    args = parser.parse_args()
    with uio_words(args.device) as access:
        for latest in (False, True):
            print(json.dumps(exercise(*access, latest)))
    print("PASS FIFO and latest-pending")
