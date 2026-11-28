# ADR-0018 — G5 row-pipeline physical disposition

Date: 2026-10-30

Status: **Proposed / unaccepted.** This is not numerical acceptance or G5 signoff.

## Proposed decision

Retain accepted fidelity32 and proceed to targeted synthesis/inference of the
functionally tested shared-row epoch pipeline. Keep 32/24/8 lanes and four cyclic
cell-word banks provisional until actual RAM/DSP/ALM and timing evidence exists.
Use source-exact host replay/observation conversion for initial integration,
while retaining the separately required source-compatible autonomous RNG and
controller/transport decisions as explicit G5 obligations.

The detailed options, logical storage accounting, replay and transport boundary,
consequences, evidence and next stop are in
`docs/architecture/P10_G5_ROW_PIPELINE_PACKET.md`.

## Acceptance conditions

2026-11-12 measurement: the fidelity32 retry completed synthesis but reports
zero block-memory bits, 393,152 registers and 110 DSP blocks on the 87-DSP
target. Keep lanes and physical storage provisional. The G5 packet records
the hierarchy results and the next mapping candidates. The 16/24/8 candidate
retains fidelity32 arithmetic and exchanges convolution throughput for
lower multiplier demand. It is provisional pending measurement.

The 16/24/8 mapping inferred the complete grid in block RAM, but used
194,769 dedicated logic registers and 126 DSP blocks. Keep the RAM
interface as the tested candidate. Prototype lower-register feature
handoffs and denser time sharing before selecting the final parallelism.

The next proposed mapping candidate is eight lanes per stage with
synchronous two-slot feature RAM handoffs. Keep fidelity32 and the
existing grid RAM interface. Measure the data movement and throughput
cost before choosing the candidate at G5.

Inspect exact functional evidence and actual target mapping/timing before freezing
the final architecture. A functional epoch simulation cannot prove DE1-SoC fit
or physical coefficient sharing. Select an explicit host/FPGA draw/conversion
boundary and physical transport, configuration/reset protocol and service model
before the complete deployment controller is finalized. Return with measured
alternatives if resources or timing fail. Do not accept row16's quality loss,
change frozen weights, or resume historical training implicitly.
