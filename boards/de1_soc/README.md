# DE1-SoC HPS mailbox bring-up

This standalone smoke IP follows ENCA-SOC-SPEC-001 rev 1.2 §§3, 8, 9 and
17 (P3). The proposed path is Cortex-A9 HPS lightweight AXI master → vendor
Platform Designer interconnect → custom 32-bit Avalon-MM slave → mailbox.
Polling is the bring-up transport. This is smoke ABI v1, identified by CLS/1,
with the previously verified four raw observation words. Section 8.1 gives an
illustrative larger map; IRQ, deadline, and model identification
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

## Timing extension 1

Read 0x7c for capability revision 1. The original smoke register offsets and
identity remain valid. Following ENCA-SOC-SPEC-001 rev 1.2 §§1.3 and 8, the
peripheral records these events at their actual clock edges:

| Byte offsets (low, high) | Last published action |
|---|---|
| 0x50, 0x54 | Observation admitted, including newest-pending replacement |
| 0x58, 0x5c | Engine accepted the queued observation |
| 0x60, 0x64 | Engine result published |

Subtract these 64-bit unsigned timestamps modulo 2^64 for queue and service
cycles. They share the peripheral clock and reset origin. The publication
counter guards the entire read of timestamps, sequence and action. Read 0x74
before and after the snapshot and retry if it changed. Validity comes from
published status. The snapshot is latest-only.

Read-only 32-bit counters reset to zero and wrap. 0x68 counts admitted
observations (including replacements); 0x6c counts evictions from latest
pending; 0x70 counts full-FIFO rejections; 0x74 counts published actions.
0x78 counts malformed write transactions (partial writes and incomplete
commit attempts). Clearing the sticky fault leaves cumulative counts intact.
At quiescence accepted minus evicted equals published, modulo counter width.

The smoke driver times sampling and first observation of publication with
the host monotonic clock. A caller may supply apply_action(action), returning
a monotonic nanosecond timestamp captured when the consumer applies the
action. Only then does the driver report sample-to-application age and
observed-to-application delay. Physical ready-to-application delay would
also include polling/detection time and requires clock calibration. The
smoke engine is manually released, so its service cycles include that hold.

The deterministic FIFO test queued six requests: five admitted, one rejected.
The first waited 1 cycle and spent 61 in service; the four buffered requests
each waited 51 cycles and spent 11 in service under that bus schedule.

## Live closed-loop co-simulation

Run python tb/soc_mailbox/run_closed_loop.py MODEL2_DIRECTORY with Icarus and
vvp on PATH (or pass --iverilog and --vvp). The interactive HDL testbench
returns the actual packet pulled by the RTL. The persistent fidelity32
software controller evaluates it and supplies the result bit at the simulated
engine boundary. The plant steps using the action read from the RTL registers.
Each plant tick is 20 ms of logical time; bus cycles and Python runtime do
not set this interval. The saved reference is checked after each episode.

All 12 conditions matched across 377 plant ticks. At 60 ms service delay,
maximum age of the action in use (including hold ticks, excluding startup
before first publication) was 240/140 ms for FIFO on seeds 10/12 and 100/100
ms for latest-pending. Survival was 17/10 versus 18/12 ticks respectively.
At 0 and 20 ms all runs reached the 40-tick cap. These are software-plant,
RTL-mailbox results with an injected delay, not fitted FPGA measurements.

### Six-seed delay experiment

Append --sweep-output experiments/mailbox_delay_sweep.json to the live
closed-loop command. The sweep uses seeds 10–15, a 150-tick horizon, and
fixed 20 ms, fixed 40 ms, or variable 20/60 ms service. Each pair of
successive dispatches in the variable profile receives one short and one long
delay in seeded random order, independent of neural-mask draws. Both policies
get the same schedule by dispatch index; a terminal episode can truncate a pair.
This is synthetic jitter and is not calibrated to a board.

The saved file contains 36 run summaries from 2,138 plant ticks. Each held-age
percentile weights every tick with a published action, including repeated
holds; startup before first publication is excluded. Accepted packets include
ones later overwritten. FIFO rejects new samples on full; latest replaces the
pending one. Loss totals depend on episode duration. A 150-tick survivor is
right-censored at three simulated seconds. At 40 ms fixed delay the median
observed episode duration was 290 ms FIFO versus 670 ms latest. With variable
delay the medians were 310 and 580 ms. All overloaded episodes terminated.
