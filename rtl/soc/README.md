# Observation mailbox register interface

Single FPGA clock, synchronous active-high reset. Writes sample a full 32-bit
word on the rising edge when wr is asserted. Reads are combinational.
Offsets below are relative byte offsets. An HPS bridge adapter must qualify
accepted transactions, define partial-write handling, and supply any required
clock crossing. The mailbox has no physical base address assigned.

| Offset | Access | Meaning |
|---|---|---|
| 0x00–0x0c | W | Four raw float32 observation words in plant order |
| 0x10 | W | Staged unsigned sequence |
| 0x14 | W | Commit the staged packet atomically (any value) |
| 0x18 | R/W | 0 four-entry FIFO, 1 newest pending. Writable only when idle and empty |
| 0x1c | R | Bits 2:0 pending count, 3 held action, 4 busy, 5 published since reset |
| 0x20 | R | Sequence associated with held action |
| 0x24 | R | Last discarded sequence (valid after a loss) |
| 0x28 | R | Cumulative rejected or overwritten samples, modulo 2^32 |

Reset selects FIFO, clears staging, invalidates pending/in-flight/results, and
holds action zero. Software writes all staging words before each commit with
ordered MMIO. A sole producer owns staging. Commit takes priority over a pull,
including when FIFO is full. The engine samples the complete head on a clock
with available and take high, and returns one result_valid pulse in a later
cycle. It must discard pre-reset work on mailbox reset. The mailbox binds the
result to the in-flight sequence. The host can read sequence, status, then
sequence again and retry on change; use unique sequences during the read window.
Results are latest-value snapshots. The bus adapter and host driver remain pending.

Run python tb/soc_mailbox/run.py with Icarus and vvp on PATH, or pass their
paths using --iverilog and --vvp. Each simulated plant tick spans multiple RTL
clocks. The bench drives the accelerator response from the recorded decision and
ready tick, and checks the independent software expectations for the selected
observation, discarded sequence, published action and tag, occupancy and holds.
