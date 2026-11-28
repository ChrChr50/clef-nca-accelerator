# G5 — Shared-row functional architecture and remaining physical decision

Date: 2026-10-30. Status: **Decision packet; G5 not accepted.**
Read ADR-0017, proposed ADR-0018, the epoch-core interface document and the
verification report. Earlier G4 row16 findings remain unchanged.

## What is implemented

One persistent four-bank grid, three tagged shared old rows, common convolution
decode, scalar-per-column operand delivery, explicit coefficient broadcasts,
three concurrent whole-row stages, mask-based MAC gating, guarded in-place
writeback, and a complete epoch barrier. Fidelity32 is the default. Tests cover
source postwrites, persistent epochs, boundaries, stalls, reset and every final
grid word. Exact commands/outcomes are in the stage ledger.

There is no autonomous RNG, complete 50–59-epoch action controller, UART parser,
FPGA wrapper, physical fit, timing or board-control result in this submission.
Supplied masks and scaled/quantized observations are an explicit test seam.

## Alternatives and consequences

| Choice | Evidence and consequences |
|---|---|
| Continue the fidelity32 row pipeline through targeted synthesis before final G5 signoff | Preserves accepted arithmetic and the requested shared-row architecture. Functional epoch equivalence is tested. DSP mapping, ROM ports, register cost and timing remain unknown; lanes/banking remain provisional pending those results. Recommended. |
| Return to the existing folded cell engine with a double grid | Existing cell arithmetic tests pass. Two complete grids alone require 393,216 state bits at fidelity32. It still needs an integrated epoch scheduler/controller; it does not inherit the new row pipeline's complete epoch test merely by sharing arithmetic semantics. Retain as capacity/routing fallback. |
| Select row16 now | Smaller declared storage/data widths, but measured control degradation at action 1150 remains unresolved in ADR-0016. Exact row16 HDL equivalence would not make its policy performance acceptable. Not recommended without a separate numerical decision. |

Logical arithmetic only, **not mapped FPGA resources**: the new fidelity32 grid
contains 196,608 bits; three old rows contain 18,432 bits. Producer outputs,
dense input registers and the owned writeback delta/old row total 120,832 bits.
The existing 1,860 kernels and 56 biases add 48,112 logical bits. Masks,
configuration-valid bitmaps, tags, observations and counters are additional.
These totals do not establish an ALM/M10K fit; wide captured rows may map to
registers rather than the desired RAM structures. Initial lane targets are
32/24/8, not 62 proven physical DSP blocks. Dense 1 has three coefficient read
groups; convolution and Dense 2 have one each. Synthesis must establish actual
replication, multiplier decomposition and critical recurrence paths.

## Proposed remaining interface decisions

- Retain one compute clock and synchronous invalidating reset in the portable
  core. Put PLLs, physical buses and any clock-domain crossing in board wrappers.
- Use the existing complete-layer configuration commit and complete-grid
  initialization validity before start. Later controller transport must make
  session/reset/reconfiguration atomic; the epoch seam alone is not that parser.
- Keep the exact supplied-grid/mask/epoch replay path. Recommend host-generated
  source draws for first verification integration; evaluate source-compatible
  MT19937 hardware separately if transport/service measurements justify it.
  A replacement PRNG is a distinct behavioral decision.
- Keep observation float32 scaling and quantization in the verified host frontend
  initially, supplying eight exact integer words to the epoch engine. Later
  wire/controller integration must preserve the four-observation E01 contract
  and prove frontend equivalence rather than reinterpret its float payload.
- Retain a portable byte-interface seam for the proposed framed UART, with HPS
  bridging as a board alternative. Physical route and measured service capacity
  remain unresolved. At 115200 baud, 8N1, 55 supplied masks alone occupy about
  0.611 seconds of wire time per action (`55*128*10/115200`), before framing.
  This is an arithmetic estimate, not measured service or an accepted deadline.
- Preserve executed-work diagnostic counters separately from full-golden
  logical diagnostics. A skipped inactive cell can omit an irrelevant internal
  saturation even though its final postwritten state is identical.

## Stop and next evidence

### DE1-SoC analysis and synthesis result — 2026-11-12

The fidelity32 memory-retry bundle completed `quartus_map` on Quartus Prime
Lite 18.1 Build 625 for Cyclone V `5CSEMA5F31C6` with two workers and
`SYNTHESIS=1`. The console reports 19m 13s, 13,657 MB peak virtual memory,
zero errors and 38 warnings. The earlier 128,192 MB out-of-memory failure
preceded this result. The RTL and processor setting both changed between runs.

| Hierarchy | Combinational ALUTs | Dedicated registers | Block RAM bits | DSP blocks |
|---|---:|---:|---:|---:|
| Full epoch core | 513,166 | 393,152 | 0 | 110 |
| State grid | 66,204 | 197,385 | 0 | 0 |
| Convolution | 224,463 | 50,920 | 0 | 64 |
| Dense 1 | 74,225 | 69,750 | 0 | 38 |
| Dense 2 | 90,189 | 42,393 | 0 | 8 |
| Shared row window | 38,996 | 18,450 | 0 | 0 |

The grid alone contains 196,608 logical state bits, which is consistent with
the grid hierarchy's reported register count and zero block-memory use.
Convolution is the largest combinational consumer. The report also shows
divider instances under convolution. The target has 32,070 ALMs and 87 DSP
blocks. Combinational ALUTs and ALMs are different units. The report lists ALM
utilization as N/A and gives 3,226 top-level pins for the wide test interface.
The resource counts rule out fitting this netlist on the target.

Start with isolated synthesis of the four grid banks using a synchronous
simple-dual-port RAM inference template. Measure inferred M10K count and
register cost, and retest read latency, collision handling and reset semantics.
Independently map convolution to measure feature selection and index logic
after making row, column and channel selection explicit. Then compare reduced
lane counts at fidelity32 and report cycle and DSP costs. Recombine candidates
after component measurements and rerun exact epoch replay before fitting a
board top. The current counts give separate reasons to address RAM inference,
operand selection and DSP demand. G5 stays open.

Raw reports are preserved locally under
`artifacts/quartus/de1_soc/evidence/2026-11-12-memory-retry/`.
The synthesis report SHA-256 is
`598116fb8dfee248145b94389f740e4780bf988c84afc74aae94198354da7e88`.
The console log SHA-256 is
`873922cda972ef8833d7692d3f39e05f3782c026709b134cf1e8f5a9fb418af9`.

### Follow-up candidates

The revised state-store template exposes 24 synchronous memories, each
256 words by 32 bits at fidelity32. The `grid` synthesis mode isolates their
mapping from the rest of the design. The revised window and dense stages use
fixed write destinations and narrower operand selection. The `epoch16`
mode maps the complete revised epoch core with 16/24/8 convolution/Dense
1/Dense 2 lanes. This halves the convolution multiplier lane count and
doubles the nominal active convolution clocks per row from 1,080 to 2,160.
Exact synthetic replay measured 84,640 versus 43,326 clocks per epoch with
the same testbench stall schedule. The mixed and zero masks passed
consecutively at 16 lanes, and the all-active case passed separately from
the verified previous grid after the continuous simulation hit its timeout.
Physical DSP usage, clock rate and fit require new reports. The optional
`epoch32` control retains 32/24/8 on the revised sources to separate the
lane-count effect from other RTL changes.

The user reported 196,608 block-memory bits from the isolated `grid` run.
The initial `epoch16` run stopped at three inline generate-loop declarations
in Quartus Prime Lite 18.1. A syntax-only revision is packaged for a rerun.
The corrected `epoch16` run passed on the same Quartus version and target.
The map report confirms `CONV_LANES=16` and records 11m 26s, 13,256 MB peak
virtual memory, zero errors and 45 warnings.

| Hierarchy | Combinational ALUTs | Dedicated registers | Block RAM bits | DSP blocks |
|---|---:|---:|---:|---:|
| Full epoch core | 92,240 | 194,769 | 196,608 | 126 |
| State grid | 13 | 9 | 196,608 | 0 |
| Convolution | 20,405 | 49,913 | 0 | 48 |
| Dense 1 | 29,610 | 69,750 | 0 | 62 |
| Dense 2 | 16,178 | 42,393 | 0 | 16 |
| Shared row window | 6,891 | 18,450 | 0 | 0 |

Quartus inferred a single logical 256 × 768 simple dual-port ALTSYNCRAM
for the grid. The RAM type is AUTO. Physical block allocation and packing
require the fitter. The dense stages account for 112,143 dedicated
registers. The full design is above the target limits of 128,300
registers and 87 DSP blocks by 66,469 registers and 39 DSP blocks.
The prior synthesis counted 110 DSP blocks. Convolution dropped from
64 to 48, Dense 1 rose from 38 to 62, and Dense 2 rose from 8 to 16.
This comparison includes operand-routing changes as well as the lane-count
change. An `epoch32` run with the revised sources would isolate the lane
effect, but would leave the current dense storage design in place.

For a DE1-SoC candidate, retain the verified grid interface and prototype
banked intermediate feature storage with narrower transfers and more
time sharing in the dense stages. Preserve row ownership, ready/valid
and all arithmetic boundaries. Use component synthesis to compare RAM
inference and DSP use before full-grid replay and another integrated map.
The folded double-grid engine remains the comparison if row handoff cost
is excessive. Both candidates keep the portable core and exact replay
boundary. The folded alternative would reduce the row overlap used by
this prototype and needs its own epoch scheduler verification.

Raw reports are under
`artifacts/quartus/de1_soc/evidence/2026-11-12-resource-retry/epoch16-success/`.
The synthesis report SHA-256 is
`6a6364418eb0845a0a12888fe5ef49f8c4967e3839d882f12a0a3e33e6d3ba6a`.

### Eight-lane banked feature candidate

The `epoch8banked` experiment uses eight MAC lanes in convolution and in
each dense stage. Each lane owns four adjacent columns. Across a stage
boundary, the producer writes one activation per lane at the end of each
dot product. Each lane has a synchronous RAM with two row slots. One slot
belongs to the producer and the other to the consumer. A ready/valid row
handoff swaps the roles only when the consumer can begin the new row.
The next stage alternates a synchronous operand read with a MAC clock.
The row tag, mask and mandatory postwrites still follow the existing epoch
controller. The delta row continues to use the existing writeback interface.

Each handoff describes eight 256 × 32 memories, or 65,536 allocated
address bits. Across both handoffs there are 102,400 useful bits and
131,072 addressed bits including padding. These are RTL storage sizes.
Quartus must report the actual inference, packing, logic and DSP use.
There are 24 logical multiplier operators, down from 48 in the previous
16/24/8 candidate. The mapping ratio for the 32 × 24-bit products must be
measured. Under continuous enable, the nominal active clocks per row are
4,320 for convolution, 4,800 for Dense 1 and 1,440 for Dense 2, before
ownership handoffs, grid transfers and pipeline drain.

Three consecutive synthetic epochs (mixed, zero and full masks) matched
the fidelity32 integer model at each intermediate layer and across the
final grid. The replay measured 189,326 clocks per epoch with its injected
stall schedule, about 2.24 times the measured 84,640 clocks for `epoch16`.
The testbench also checked reset during the next epoch. The ledger records
the exact command and comparison counts.

Keep the `epoch16` candidate as the measured comparison and advance the
banked candidate to integrated mapping. A folded grid engine remains a
fallback if the banked row handoffs or the remaining writeback registers
still exceed capacity. Recheck both portability and actual memory port
cost when mapping to a later ASIC memory macro.

### Original G5 decision criteria

The recommendation is to authorize targeted synthesis/inference of this
fidelity32 candidate before accepting final G5 lanes/storage/transport. Report
mapped RAM/DSP/ALM counts, recurrence timing, bank conflicts, routing estimates
and achievable clock with explicit tool/device identities. If it does not fit,
return with measured alternatives; do not silently select row16 or change the
local graph. After G5 is accepted, implement the action controller, exact draw
assignment, integer readout/argmax, recovery and transport, then complete P12–P14
verification. No board performance or restored paper-level performance follows
from this functional epoch result.
