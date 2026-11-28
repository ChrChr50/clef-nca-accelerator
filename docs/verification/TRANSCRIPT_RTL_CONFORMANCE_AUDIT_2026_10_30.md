# Transcript-to-RTL conformance audit — 2026-10-30

Scope: the user asks to read two supplemental transcripts completely and check whether the current implementation follows their accurate/intended architecture. This is an audit and targeted verification, not authorization to resolve G4, resume numerical qualification, or implement missing later-stage mechanisms. Production RTL, accepted contracts and imported specifications are unchanged.

## Complete-read record

Both supplied files were read completely, including the mathematical text and the final comprehensive recommendation:

| Transcript | Location under `C:/Users/skywa/.codex/attachments/` | Lines | Bytes | SHA-256 |
|---|---|---:|---:|---|
| T1: row operands, weights, banks and three-row buffering | `cac99039-5192-4f5b-a097-fbc4c7337cb7/Pasted text.txt` | 889 | 16351 | `3A3324A1B07F1F954FF3A7D97BE33508122BC047C13E98C6BFF51B9E73418479` |
| T2: parallelism, bank orientation, multiple readers and final recommendation | `f3a87646-1914-4112-8c5d-f2415cfe8c82/Pasted text.txt` | 1162 | 23503 | `A081EC94B160F186B0397A03D3205E1EE06D09AA3C9D78F3381534466C6CA8EF` |

Total: 2051 lines / 39854 bytes. Attachments were not moved or edited. The user's exploratory questions are distinguished from the transcripts' subsequent recommendations. Embedded “freeze/proceed” wording is reviewed as transcript content, not treated as a new gate acceptance or implementation command.

Governing context read: AGENTS, complete builder skill/invariants/stage contract and row continuation reference, current ledger, ADR-0015 and proposed ADR-0016, corrected row implementation contract, existing/new RTL and bench sources. Both original model-freeze and accepted arithmetic loaders validate. Fidelity32 remains accepted; row16/G4 and final G5 remain unresolved.

## Verdict

The implementation is **partially conformant component RTL**, not the complete transcript architecture. Its row arithmetic and ordinary request/input/response register ownership are consistent with the intended computation. The key shared-memory frontend optimization, generation-safe in-place scheduler and connected multi-stage row pipeline are still missing. Some physical-sharing and PPA statements cannot be confirmed without synthesis.

This matches the implementation's existing explicit prototype boundary. It must not be summarized as “the transcripts' optimized accelerator is already implemented.” Passing arithmetic/memory component benches does not close the missing architectural requirements.

## Recommendation-by-recommendation comparison

| ID | Intended recommendation | Current source evidence | Result |
|---|---|---|---|
| TA-01 | 32×32 cells, six persistent channels | `nca_banked_state.sv:6` defaults to ROWS=32, COLS=32, CHANNELS=6 | Correct storage dimensions; no complete recurrent controller |
| TA-02 | 32 parallel convolution MAC lanes, one column/lane | `nca_row_stage.sv:51` generate loop; bench instantiates INPUTS=54, OUTPUTS=20, LANES=32 | Verified convolution configuration; no production top instantiation |
| TA-03 | One scalar operand and one scalar coefficient per lane per MAC cycle | `nca_row_stage.sv:57`–60 selects one word and one coefficient and multiplies them | Implemented; does not mean 54 parallel multiplies per cell |
| TA-04 | Do not store 32 separate 54-word patches | `input_row` at line 38 captures CELLS×INPUTS words at line 104 | **Not implemented as recommended** for convolution: it captures all 32 patches |
| TA-05 | Three shared old-row buffers | No line-buffer module or register set connected to the convolution stage | **Missing** |
| TA-06 | Reuse two rows and fetch one new row on advancement | No refill/rotation/row-assembler controller | **Missing**; no measured frontend traffic reduction |
| TA-07 | Shared decoding of neighborhood offset/channel | Shared `term`/`slot` exists; no hardware decode into `(dr,dc,ch)` over three shared rows | Partial: arithmetic index shared, intended spatial operand delivery missing |
| TA-08 | 32 selectors read the shared rows, with virtual zero padding | Current selectors read private patch segments; bench supplies arbitrary flattened arrays | **Missing shared-row selectors/padding frontend** |
| TA-09 | Shared logical convolution coefficients | One `kernel` array, line 35; all convolution lanes select the same coefficient sequence | Functional sharing verified; physical single-ROM broadcast unproven |
| TA-10 | One explicit coefficient fetch/address broadcast for convolution | Per-lane reads generated at line 59; no standalone shared coefficient output | Needs explicit physical implementation or synthesis proof; do not claim 32 weight copies either |
| TA-11 | Shared logical parameter set for each dense layer | Same generic kernel array; 24/8 lane configurations tested | Functional yes; Dense 1 needs three coefficient groups, not one scalar fetch |
| TA-12 | 24 Dense-1 and eight Dense-2 MACs | Existing bench parameterizes these configurations independently | Verified components; not 64 simultaneously connected MACs in a top-level accelerator |
| TA-13 | Whole-row stage completion | One `resp_valid` after all slots/terms, line 118 | Implemented; partial intermediate words are not a completed row |
| TA-14 | Ordinary producer results / consumer input registers with handshakes | Input capture line 104, held response and `req_ready` lines 47–49 | Implemented at one component; inter-stage wiring/overlap untested |
| TA-15 | Multiple rows occupy different neural stages concurrently | No top instantiates/wires the three row-stage configurations | **Missing integration** |
| TA-16 | Efficient logical row delivery; flexible physical banking | Four cyclic column banks, cell-word transfer interface, eight beats/row | Deliberate later alternative, not literal eight-wide-bank layout; row assembly absent |
| TA-17 | Shared register data can fan out to multiple readers | Electrically valid principle; current convolution patch segments already contain separate copies | Intended shared-row fanout not yet implemented/verified |
| TA-18 | One persistent grid, no whole-grid second copy | Banked memory holds one grid | Component uses one grid; complete in-place epoch correctness not yet implemented |
| TA-19 | Preserve old generation until its last reader captures/consumes it | RAM only implements local collision retry; no old-row-release input/controller | **Missing generation guard** |
| TA-20 | No fixed blanket 33-NOP requirement | No such delay appears in the component code | No unnecessary blanket delay; real dependency scheduler still missing |
| TA-21 | Generate masks and gate unused arithmetic | Row-stage interface has no mask; all live lanes execute | **Missing mask-driven skipping**, distinct from ordinary idle/backpressure handling |
| TA-22 | Masked residual/postwrites, row writeback and epoch drain barrier | Guard-add primitive exists; no integrated postwrite/commit controller | **Missing integration**; software remains the authority |
| TA-23 | Parameterized physical memory/parallelism | BANKS and arithmetic geometry/width parameters exist | Implemented at component level; bank sweeps/physical selection unmeasured |
| TA-24 | Synthesis/PPA evidence before claiming efficiency, fit or speed | No current Quartus fit/Fmax/power or buffer-vs-capture comparison | **Unverified**; nominal cycle math is not such evidence |
| TA-25 | Numeric precision selected through validation | Both widths simulated; fidelity32 loader accepted, row16 unaccepted | Transcript's 16-bit values are an older candidate, not current numerical acceptance |

## Most important gap: shared row storage versus patch capture

For convolution, the current request contains `32*54` state words, and all of them are latched into `input_row`. At 16 bits this is **27648 bits = 3.375 KiB**. At 32 bits it is 6.75 KiB. The 32 independent neighborhood contents are physically representable and may even be inconsistent with a single spatial grid; the existing bench intentionally generates them independently for arithmetic testing.

The transcripts recommend only three 32×6 old-state rows, **9216 bits = 1.125 KiB** at 16 bits, plus shared `(dr,dc,ch)` control and local selection. That interface exposes the spatial overlap explicitly and does not require a captured 54-word vector per column. A synthesizer cannot safely infer all those overlap relationships from the current arbitrary-patch input interface.

Thus the current module is a useful learned-convolution arithmetic prototype, but it is not the recommended optimized convolution frontend. This gap was already acknowledged in the corrected contract; the new transcripts reinforce its importance.

## Weight sharing: distinguish logical equality, memory ports and physical mapping

For the tested target schedules, `SLOTS=ceil(32*OUTPUTS/LANES)` and destination `lane*SLOTS+slot`:

| Stage | Slots | Neuron index | Distinct coefficient addresses per arithmetic cycle |
|---|---:|---|---:|
| Conv 32 lanes, 20 outputs | 20 | `(20*lane+slot)%20 = slot` | **1**, broadcast to 32 lanes |
| Dense 1: 24 lanes, 30 outputs | 40 | `(40*lane+slot)%30 = (10*lane+slot)%30` | **3**, each shared by eight lanes |
| Dense 2: eight lanes, six outputs | 24 | `(24*lane+slot)%6 = slot%6` | **1**, broadcast to eight lanes |

The complete valid schedule was enumerated and an HDL audit verifies that every convolution lane receives the expected same coefficient at each arithmetic step, using distinct public synthetic coefficient values. There is one logical array in the SV source, not 32 separately declared learned parameter arrays.

However, the generated per-lane read expressions do not prove a single physical RAM port/ROM and one shared routed coefficient bus. Synthesis may share, implement muxed registers, or replicate storage to meet apparent port demands. A dedicated common convolution address/ROM output is the clearest implementation of the recommendation. Any physical replication required for routing/timing should be measured and reported, not confused with learning different weights per cell.

The transcripts' broad “one logical ROM per layer” is compatible with this table. Interpreting it as **one single-read scalar ROM per cycle in every stage** would be incorrect for Dense 1's stated lane schedule.

## Memory banking is a different later proposal, not a silent equivalent

The transcripts' example uses eight contiguous column-group banks, each returning four complete cells, so eight 384-bit fragments form a whole 3072-bit row at 16-bit precision.

Current default memory uses **four cyclic column banks**:

`bank = column % 4`, `address = 8*row + floor(column/4)`.

Each bank returns one 96-bit cell; four cells form a beat, and eight beats assemble a row. A bank contains eight non-adjacent column positions per row, not one contiguous four-column group. Simply setting BANKS=8 gives eight cell words per beat, not the original eight 384-bit row fragments.

This matches the later ADR-0015/corrected contract recommendation to reduce wide/shallow memory waste. The transcripts explicitly allow more serialized row assembly and prioritize actual mapping over a fixed bank count. It is therefore a legitimate candidate alternative, but not a measured optimum or a literal implementation of their eight-wide-bank example. The required row assembler and refill scheduler are not yet present.

## Critical distinction: collision arbitration is not generation safety

`nca_banked_state.sv:26`–35 gives a same-address write priority and stalls the read. On retry, the read returns the **new** data, exactly as `tb/row_stage/memory.py:49`–56 verifies.

That behavior avoids undefined physical SRAM read-during-write results. It does not preserve an old-generation value for a waiting NCA consumer. If that consumer still needs old state, granting the write has already lost the required value unless a line buffer/snapshot retained it.

The final scheduler must withhold the write grant until all required old values have been captured/consumed, or explicitly source them from retained old-row buffers. The memory module's own comment correctly assigns generation safety to the caller. No such caller exists yet. Therefore passing collision tests cannot be presented as proof of synchronous in-place NCA updates.

Multiple readers of a stable register are safe fanout. Multiple independent SRAM addresses need ports/banking/arbitration. Neither fact removes the old/new-generation requirement. Boundary padding should remain virtual zeros; no extra stored padding row is necessary.

## Timing and tests: what was actually measured today

Fresh Icarus simulations were run against the unchanged RTL using the project's ignored local simulator. Python was `.venv-p05/Scripts/python.exe` (3.12.14 / NumPy 2.3.5). Process restrictions required the reviewed simulator execution lane; no external CI was dispatched.

| Command | Result on 2026-10-30 |
|---|---|
| `tb/row_stage/run.py` | PASS, eight configurations, 24 rows, 11904 output-word comparisons; active cycles 1080/800/720; seven-lane tail 840 |
| `tb/row_stage/memory.py` | PASS at 16/32 bits; all 6144 scalars, concurrent accesses and collision retry |
| `tb/row_stage/audit_transcripts.py` | PASS at both widths; convolution coefficient sequence common across 32 lanes; **1080 active cycles, 1081 clocks between accepted requests** with always-ready output and continuous requests |
| Existing accepted freeze/arithmetic loaders | PASS; original freeze and accepted-G4-fidelity32 unchanged |

The one-clock difference is the current request-capture/control boundary. It is not a wrong dot product, and the original ideal pipeline estimates explicitly exclude additional overhead. But the component's 1080 active-cycle counter cannot be cited as a measured row initiation interval of 1080. Full-stage overlap and the approximately 36080-cycle epoch remain unimplemented estimates; line refill, capture, commit and port stalls must be counted.

The standard arithmetic bench generates arbitrary 32×54 convolution inputs and tests separate layers. It does **not** test a spatial three-row frontend, top/bottom/left/right padding, whole-grid old-generation snapshots, circular-row reuse, a connected three-layer pipeline or mask/writeback integration. This audit's additional bench tests coefficient sequence and request spacing only; it does not close those gaps.

## Required implementation and acceptance work when continuation is authorized

1. Resolve the outstanding numerical gate without importing a 16-bit acceptance from the transcripts.
2. Add three tagged old-row buffers, rotation/refill/zero-padding and shared neighborhood decoding; replace the production convolution patch-capture interface with 32 scalar operands per arithmetic cycle from those shared rows.
3. Make common convolution coefficient fetch/broadcast explicit; implement Dense-1's three read/broadcast groups and Dense-2's common stream, with real port/timing mapping.
4. Connect the three stages and ordinary input/result registers, validate simultaneous row occupancy, and measure actual request intervals/throughput under stalls. No redundant intermediate FIFO pair or second full grid is required.
5. Add the banked-memory row assembler, tagged old-row-release guards, pending-row/writeback ownership, mandatory source postwrites and epoch drain/visibility barriers. Treat logical mask/RNG identities independently of physical stalls.
6. Add mask clock enables only with exact state/action/RNG equivalence and explicit executed-work diagnostic semantics. Preserve mandatory writes on zero masks.
7. Verify actual full-grid epochs against the golden under forced stalls and boundary cases. Count frontend row reads separately from residual writeback rereads. Then perform physical banking/buffering comparisons and Quartus mapping/timing before PPA claims.

The mathematical stencil traffic argument is sound: retaining rows can fetch the 1024 real cell states once for neighborhood delivery per epoch. The naive 9216 figure is an upper-bound logical neighborhood count including boundary padding, not an unavoidable physical read count. Separate writeback rereads add traffic. The buffer does not reduce the learned MAC count; fewer reads do not by themselves prove lower total latency, area or energy.

## Audit disposition

No production RTL or accepted ADR was changed; no gate was accepted and no numerical/qualification run resumed. Added only this report, a safe synthetic audit bench, and ledger/traceability/test-documentation entries. Existing staged publication changes were preserved. Current stage state remains G4 return; the arithmetic/storage prototypes are verified in their limited scopes, while the transcript's complete optimized frontend/controller remains incomplete.
