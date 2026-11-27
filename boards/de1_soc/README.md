# DE1-SoC HPS mailbox bring-up

This standalone smoke IP follows ENCA-SOC-SPEC-001 rev 1.2 §§3, 8, 9 and
17 (P3). The proposed path is Cortex-A9 HPS lightweight AXI master → vendor
Platform Designer interconnect → custom 32-bit Avalon-MM slave → mailbox.
Polling is the bring-up transport. This is smoke ABI v1, identified by CLS/1,
with the previously verified four raw observation words. Section 8.1 gives an
illustrative larger map; timestamp, IRQ, deadline, and model identification
belong to later integration. Host sequence identifies the source sample. The
test-only engine computes the parity of the complete 160-bit packet and
waits for an explicit release. This makes overlap reproducible on Linux.

## Board integration

1. Open a copy of the board-revision-matched Quartus 18.1 reference project
   with its working HPS pin/DDR configuration and enabled lightweight bridge.
   Add this directory to the Platform Designer IP catalog search path.
2. In the loaded Qsys system source attach_mailbox.tcl and call
   attach_clef_smoke with the actual lightweight master, peripheral clock,
   synchronized reset source, and a verified unused 128-byte-aligned bridge
   offset. Validate the system and address map; generate and save the system.
   Build the board project, check fit/STA and publish the generated mapping
   alongside the programming file. The Tcl has not been run in Quartus here.
3. On the board enable the bridge using the reference project's boot flow.
   Bind a dedicated Linux UIO device to the generated peripheral resource.
   Use its mapped device-memory region; do not map a guessed physical base.
   Run as the sole producer after peripheral reset. With Python 3:

       python3 mailbox_smoke.py /dev/uioN

   Save the firmware build identity, generated address, UIO mapping and output.
   A physical pass requires both policies to complete on the Cortex-A9.

## Smoke register additions

The portable mailbox offsets are documented in ../../rtl/soc/README.md.
The 128-byte window adds byte offsets 0x40 (RO identity 0x434c5301),
0x44 (RO most recently dispatched sequence), 0x48 (read engine active;
full-word write releases the current result), 0x4c (read sticky fault; full-word
write clears). Use ordered aligned 32-bit accesses. A partial write flags a
fault and has no other effect. Commit requires all four words and sequence
since reset or previous commit; an incomplete commit clears staging validity,
flags the fault and leaves the queue alone. A word address on Avalon corresponds
to its byte offset divided by four. Reads complete combinationally; full-word
writes are accepted at the rising edge.

## Local evidence

Run python tb/soc_mailbox/run_avalon.py from the root with Icarus and vvp on
PATH. It drives the same smoke procedure against the RTL through bus-functional
accesses. Run tb/soc_mailbox/run.py separately for the 12 software traces.
The UIO mapping, generated bridge, clock/reset routing, timing and physical ARM
execution require the board project and lab hardware.
