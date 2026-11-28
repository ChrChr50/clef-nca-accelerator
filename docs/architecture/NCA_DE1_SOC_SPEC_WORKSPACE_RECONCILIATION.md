# Imported row-pipeline specification: workspace reconciliation

Date: 2026-10-28. Scope: document import and architectural audit only.

This report accompanies `NCA_DE1_SOC_RTL_ARCHITECTURE_SPEC.md`, revision 1.0. It does not accept G5, supersede G4, execute a stage, or authorize training. The imported specification is preserved unchanged; its embedded declaration of decision authority is not itself a repository ADR acceptance. The transcripts do establish the user's intended direction: 16-bit fixed point **with validation**, row-level lockstep with multicycle arithmetic, in-place state storage, and throughput optimization without a hard 20 ms deadline.

## 1. Import and complete-read record

The specification was moved from `C:\Users\skywa\Downloads\NCA_DE1_SOC_RTL_ARCHITECTURE_SPEC.md` to this directory. Before/after SHA-256 matched:

`BBEC3B53171525E531AC956B355AEC52ABC85D405EE9656A74D0745FEC41580C`

The file has 43,330 bytes and 529 lines. All lines were read, in numbered ranges 1–180, 181–360, and 361–529. No formatting, line endings, wording, or decisions in that file were edited. The source file was removed by the successful move.

All five supplied transcripts were also read completely. Paths below are relative to `C:\Users\skywa\.codex\attachments\`, each ending in `Pasted text.txt`:

| Attachment directory | Lines | Bytes | SHA-256 |
|---|---:|---:|---|
| `f2794d4d-fb83-4327-b067-2438ddccbf57` | 376 | 7,426 | `D2B1279C2C407BFE4A411579E1B7F672D6993FB9B79FD7DBA8C32F8D57AD0064` |
| `ab617ee8-1fb6-4a04-8669-985a59d813c4` | 1,036 | 28,747 | `B50AB5498B6DF835AD40F907C48174D6272962098F2DA94923C3CE41BFB0494F` |
| `98dd4f8d-d2e1-409d-971d-c38931f1fe41` | 681 | 15,212 | `CB0A38F5EAFEEA49B3823CC0CB951F9FD9EE421FEBDC9A6785E14E0EEDD0FADE` |
| `28ed34d9-ff8c-4eed-981a-61afe8574b0b` | 100 | 7,500 | `30BDB6A81D163D456CD1B06371B5DBA97F62282573E98497973CF89A1C23C189` |
| `857b2b57-414c-46fd-8646-b4bd97cdc733` | 718 | 18,574 | `0F607807391CA039301949E7CCF6E90E379969895EB17A084365B8FB4252BB0C` |

That is 3,440 lines across the specification and transcripts. Transcripts remain in their supplied locations. Their speculative estimates are design rationale, not measured results.

The audit used the project builder skill and its invariants/stage/downstream contracts; current ledger and stage prompts; accepted ADR-0008/0009/0011/0012; P08/P09 decisions and reports; original operator, deployment and integer manifests/code; current RTL; traceability; embodied vision/resumption plan; and October 20 distribution evidence. It preserves the original-paper reference and the historical Hanoi artifacts.

## 2. Actual current status

The broad recollection is correct: the implementation has reached P09, G5 is unresolved, and a complete controller has not been implemented. There is newer verification evidence than the old summary rows suggest.

| Area | Current evidence and remaining boundary |
|---|---|
| P03 | Original operator/reference is complete with documented empirical limitations; reuse it unchanged. |
| E00–E02 / G3E | CartPole benchmark and deployment protocol selected; no return to Hanoi training. |
| P06 / ADR-0011 | Released model2 explicitly frozen despite 6/10 horizon completions; the result was not upgraded to a qualification pass. |
| P07 / G4 / ADR-0012 | fidelity32 accepted: state/activation 32/F24, weight 24/F22, accumulator/bias 62/F46. Integer quality evidence is bounded, not full-horizon certification. |
| P08/P09 | Implemented; **synthetic HDL CI passed** in the October 20 distribution evidence. Checkpoint-derived HDL signoff and synthesis remain pending. |
| P10 / G5 | Architecture decision unaccepted; grid storage/scheduler not implemented. |
| P11/P12 | Complete recurrent core and integrated co-simulation not implemented. |
| P13/P14 | No board integration, measured fit/Fmax/power, or closed-loop FPGA signoff. |

The later ledger entry, `docs/STATUS.md`, and `docs/verification/SOURCE_DISTRIBUTION_CHECKS.md` record hosted synthetic Icarus success at commit `8491a5a84acc42a26dc857d69ef51d21da892d50`, Actions run [39435847067](https://github.com/ChrChr50/clef-nca-accelerator/actions/runs/39435847067). This audit read that saved evidence; it did not independently rerun the hosted job. Older P08/P09 wording that all HDL execution is unavailable needs reconciliation, while retaining the dated historical statements.

The local checkout has substantial pre-existing changes associated with source distribution. Several local governance files are staged for removal from Git tracking but remain physically present and ignored. This audit does not undo that work, restore historical tracking, or infer that the detailed ledger is absent. No remote synchronization claim is made.

## 3. What the proposed architecture means

It is a shared, row-streaming NCA accelerator. It preserves 1,024 logical cells, their persistent six-channel states, the shared local neural rule, and synchronous generations. It does not instantiate a complete neural network engine for every physical cell.

The pipeline processes a whole row through learned perception, dense layer 1, dense layer 2, and writeback. Successive rows overlap. Convolution has 32 MAC lanes, one per column; the 24 and eight downstream lanes are shared across row outputs. Thus “row lockstep” means that all columns cross each **stage boundary** together, not that every column has its own dedicated arithmetic unit in every layer. The transcripts explicitly permit this multicycle organization.

In-place storage is compatible with a synchronous NCA if each neighborhood still sees the entire old generation. A second complete grid is sufficient but not necessary. Retained old-row snapshots, precise ownership, and write-release conditions can provide the same semantics. This is a proof obligation, not an algorithmic obstacle.

This direction remains compatible with the fixed-weight CartPole ancestor of Clef. It supplies no additional evidence for autopoiesis, causal closure, or a fully distributed physical organism. Those research claims and stages remain separate.

## 4. Algorithm and contract reconciliation required before implementation

Line references below refer to the unchanged imported revision 1.0. The executable P03/P06 contracts resolve model facts; these should not be rediscovered or guessed.

| Spec location | Finding | Required reconciliation |
|---|---|---|
| Lines 20, 85–86; RNG section | 50–60 inclusive differs from the source's upper-exclusive interval. | Preserve **50–59** for the reference benchmark. If 60 is wanted experimentally, label it a separate changed schedule. A 60-epoch diagnostic vector is harmless if not confused with the action schedule. |
| Lines 66, 490–494 | Parameter count is presented as unresolved. | Already resolved by P03: **1,916 parameters = 1,860 weights + 56 biases**, shapes 3×3×6×20, 20×30, 30×6 plus 20/30/6 biases. Paper's 1,854 is not the executable count. |
| Lines 76–78 | Treating identifier channels as immutable/preserved is not the executable rule. | After residual update, clear channels 2/3 globally, clear active input cells completely, then apply markers and observations. Initial random channels need this first-step clearing. |
| Channel semantics and masked-cell assertions | Output channels 4/5 accumulating **+1 every epoch** are omitted; “inactive cell unchanged” is too strong. | Preserve output increments even when mask=0. Mask suppresses learned delta, not mandatory postwrites. Input replacement, identifier clears and output markers still happen. Fix the corresponding assertions. |
| Line 78; initialization section | Preinstalling markers into the random initial grid changes the first epoch. | Initialize the accepted raw seeded random grid, then let the normal post-update rewrite establish markers. Any alternative requires explicit changed-model treatment. |
| Line 85; control sequence | Writing the new observation before the first epoch moves input injection earlier. | Hold the new observation for **post-update** injection on each epoch. The first epoch uses the previous grid, including the previous action's input values or the initial raw random state. Do not silently remove this source behavior. |
| Line 86 | Strict left-score greater-than, otherwise right, chooses right on ties. | Use lowest-index argmax: left on equality (`left >= right`). Coarse quantization can make ties more common. |
| Lines 84, 122; transport | Host supplies already scaled/quantized values. This can relocate a frontend, but is not automatically equivalent to the existing seam. | Preserve the public four-unscaled-float32-observation contract through a tested adapter: source float32 scaling exactly once, then declared quantization. Do not scale twice or replace source float32 multiplication with a different rounding path. |
| Lines 90, 114 | Coordinates/scales appear unknown; missing biases may be zero-filled. | Use frozen constants and require all six tensors. A missing model2 bias is an error, not a permissible zero default. |
| Lines 98–105 | Q-format labels conflict with the stated “integer bits including sign” convention. | Specify signed width and fraction explicitly: state **16/F10**, weights **16/F12**, products **32/F22**, accumulator/bias **48/F22**. Ranges stated for state/weights are consistent with these pairs. Do not infer widths from ambiguous Q5.10/Q3.12/Q8.22 labels. |
| Lines 109–111 | Bias-first and ReLU-after-requantization differ from the accepted operation description. | Bias-first can give the same integer result if all intermediate sums are proved in range. ReLU commutes with monotonic zero-preserving rounding/saturation for the final value here, but saturation counters can differ. Declare and test intermediate/counter semantics; do not claim these necessarily change every output. |
| Line 122 | Proposed ROMs are output-major; current exported local-rule images are input-major within each layer. | Explicit transpose/repacking with address tests and exact round-trip checks. Changing widths alone is insufficient. |
| RNG section | xorshift32 initialization/masks/step counts replace the accepted source-aligned streams. | Distinguish operator equality under supplied draws from equality for the same seed. Separate streams and reproducibility are useful, but do not establish source-sequence or statistical equivalence. Preserve source replay and validate any deployed replacement separately. |
| Line 129 | Quantization-aware retraining is offered as a fallback. | It would change the frozen weights and require a new model acceptance/freeze, not merely an arithmetic implementation change. No such training is authorized here. |
| Line 482 | “6,144 cells” conflates scalars and cells. | 1,024 cells, 6,144 state scalars. |

Frozen input order is `(11,26),(25,20),(5,20),(19,6),(19,26),(5,12),(25,12),(11,6)`: duplicated x, velocity, angle, angular velocity, with source float32 scales 2, 0.25, 4, 0.15. Output positions are `(13,16)` and `(17,16)`, read from channel 0. Copy these from executable manifests, not this prose table, into generated artifacts.

The accepted model2 blob SHA-256 is `ee8e4ad597d73dc616e60e91a5af056c96beb9f2c18652cfb1a1906247fbc009`; upstream revision is `8c85be11b0838ea14ac51a11dac3098db43afed2`. Model identity remains independent of a new quantized-image hash.

## 5. The 16-bit choice reaches back to P07/G4

The transcript explicitly chooses 16-bit **with validation**. The integration task should honor that direction, not ask the user to choose the same preference again. It must also distinguish a chosen design target from a numerically accepted replacement.

The repository currently accepts fidelity32. The new 16/F10 state and 16/F12 weights are not one of the previously tested candidates. Even compact18 had finer fractions (state F12, weights F14), and it changed some actions in the bounded trials. Those observations do not prove that the new candidate will fail; they do rule out treating it as already verified.

The recorded minimum float action margin was approximately 0.00000719726. The proposed state quantum is 0.0009765625, about 136 times that margin. This is a sensitivity warning, not a mathematical prediction of control failure. The observed float state range fitting within approximately [-32,32) does not establish that rounding feedback will preserve long recurrent trajectories.

Required follow-on numerical work is a versioned **P07 extension / superseding numerical ADR**, preserving the old accepted evidence:

1. Instantiate the candidate with unchanged frozen weights and exact source semantics; bind widths, rounding, saturation, bias order, scales, tensor/image layout and source identity in a new manifest.
2. Prove accumulator and residual/marker bounds, then validate scalar/layer/cell/epoch equality against an independent integer implementation.
3. Regenerate independent vectors, including zero masks and output-marker accumulation. A zero-delta output increments channels 4/5 even with a zero mask; 16/F10 eventually saturates in that stress case. This does not imply the trained controller necessarily does so, because its learned deltas can counteract the increments.
4. Compare paired float, accepted fidelity32 and new candidate trajectories using the same initial grids, step counts and masks; report saturation, drift, margins, ties, action divergences, completion/failure distributions and uncertainty.
5. Include full accepted horizon runs, not only one-step matching or 1,000 CA epochs. A normal episode can exceed half a million CA epochs. Preserve failed-seed evidence and the 6/10 float baseline.
6. Predeclare what “acceptable quantized deviation” means before tuning. The previous explicit model freeze does not authorize an arbitrary new performance loss.

If the candidate meets the newly agreed evidence standard, accept a superseding numerical decision and point downstream loaders at the new version. Do not edit the old manifest in place or retrospectively claim its tests validated 16-bit. If it does not meet that standard, report the failure and evaluated alternatives; retraining and weight changes remain separate decisions.

## 6. Hardware feasibility: useful proposal, unresolved implementation details

### Pipeline timing

The stated ideal arithmetic lengths are internally consistent under the assumed one-MAC-per-lane-per-cycle implementation:

| Stage | Lanes | Nominal row cycles |
|---|---:|---:|
| Learned perception | 32 | 20×54 = 1,080 |
| Dense 1 | 24 | 40×20 = 800 |
| Dense 2 | 8 | 24×30 = 720 |

At a row initiation interval of 1,080 cycles and a 2,600-cycle arithmetic path, 32 rows take `31×1080 + 2600 = 36,080` cycles before unaccounted overhead. At 55 epochs this is 39.688 ms at 50 MHz, 26.459 ms at 75 MHz, or 19.844 ms at 100 MHz. These are **schedule estimates**, not measured FPGA performance. Source 50–59 has a 54.5 mean when uniform; 55 is a representative count, not its exact mean.

Bias loads, final reductions, ROM/BRAM latency, rounding, mask generation, row refill, writeback, stalls and transport must be included in the actual schedule. A 48-bit feedback accumulator supporting one term each cycle must be synthesized and timed. “64 MAC lanes” does not establish “64 DSP blocks,” a target Fmax, or fit. The split is a candidate, not a demonstrated optimum.

### Activation storage and ports

The architecture needs more explicit intermediate-buffer ownership than the spec supplies:

- Conv row r+1 starts at cycle 1,080, while Dense 1 may consume row r perception values until cycle 1,880. A single shared perception array can be overwritten while still needed. Provide two row banks, private capture, or a proved equivalent ownership scheme.
- Dense 1 row r+1 starts at 2,160 while Dense 2 row r may run until 2,600; hidden arrays need corresponding ownership and backpressure rules.
- Intermediate ping-pong buffers do not violate the user's prohibition on a second **complete state grid**.
- For the proposed Dense 1 indexing `z=40*lane+j`, all 24 lanes require three distinct output-neuron coefficient addresses at a given j (`h=(10*lane+j)%30`), with broadcast groups of eight, plus their activation reads. One ordinary single-read ROM is insufficient without banking/replication or another schedule.
- Dense 2's `z=24*lane+j` shares the same output index across its eight lanes; coefficient broadcast is easier, but activation ports still need design.

Stage-boundary lockstep, valid/ready behavior, row IDs, array ownership and allowed stalls must be specified together. Buffer capacity cannot be deduced from total bit count alone.

### In-place state and line-buffer safety

Three old-state row buffers can preserve the 3×3 stencil. The conservative release condition “write row r only after convolution of row r+1 is done” is plausible because no later convolution needs old row r. First/last rows, zero padding, row-buffer rotation and tagged generations need explicit special cases and assertions.

However, a release guard must also be live under backpressure. If pending writeback blocks upstream progress while waiting for a later convolution, a naive implementation can deadlock. Prove sufficient buffering/credits and continued progress; the nominal unstalled timing is not a proof. Row refill, writeback's reread of old target state, and writes compete for memory ports. Define arbitration and same-address collision avoidance rather than relying on vendor read-during-write defaults.

Host snapshots/readout must not expose a partially committed generation. Reset/error midway through in-place commit can invalidate the grid; recovery must explicitly reinitialize or otherwise prove a valid state, not blindly continue.

### Physical RAM cost

At 16 bits, one state grid is 98,304 bits = 12 KiB; three row buffers are 9,216 bits = 1.125 KiB. This is logical capacity, not allocated FPGA RAM.

The proposed eight 32-deep × 384-bit banks are extremely wide and shallow. Using a 256×40 simple-dual-port M10K mode, width packing alone suggests `8×ceil(384/40)=80` blocks for the state array, before other storage and mode constraints. This is an **inference from supported memory geometry**, not a Quartus result. See the official [Cyclone V M10K configuration tables](https://docs.altera.com/r/docs/683375/current/cyclone-v-device-handbook-volume-1-device-interfaces-and-integration/m10k-blocks-mixed-width-configurations).

Four 768-bit banks or sixteen 192-bit banks also give 80 blocks under this simple calculation; changing bank count alone does not guarantee savings. Narrower sequential refill within the long compute interval may improve packing, but changes the detailed memory schedule and must be evaluated. Compare total state, activation, coefficient, mask and FIFO resources, including any replication needed for ports. Single-grid storage saves logical state duplication; it does not by itself prove the best physical implementation.

The transcript's roughly ninefold neighborhood-read reuse is a stencil-fetch argument, not a whole-system memory-traffic result. The proposed residual writeback rereads old target states, and coefficient/activation traffic remains. Report actual transactions by memory and operation.

## 7. RNG, skipping and host protocol

**Exact work skipping.** Masked delta arithmetic can be disabled without changing the result if all mandatory postwrites still execute and logical draws/counts remain unchanged. Fixed stage latency mainly reduces switching; it does not promise proportionally lower action latency. Physical savings require measurements. Identifier-channel delta outputs are discarded by the source rewrite; any additional skipping should be proved against that rewrite, not introduced as a changed rule.

**RNG.** Filling a 1,024-bit mask from a 32-bit-state xorshift generator is deterministic but does not produce 1,024 statistically independent bits in the strict sense. Marginal 50% activity alone is insufficient validation. Establish draw order, stream separation, reset, seed expansion, nonzero-state handling, mask bit/coordinate order, count rejection sampling, and invariance to stalls. Correct the count range to 50–59. Supplied initial-grid/mask/count replay must bypass deployed RNG differences for exact comparisons.

**Transport.** The UART framing is a useful concrete G5/P13 candidate, but the physical DE1-SoC connection and board revision are unverified. USB-Blaster is not automatically a direct FPGA UART, and an HPS serial port needs an explicit forwarding path if used. Keep byte transport and vendor integration behind wrappers; synchronize external serial inputs/reset appropriately despite a single core clock.

The frame description still needs payload layouts and widths, signedness, byte order, READY capabilities/model/arithmetic identity, reset/session semantics, sequence wrap, CRC/error handling, bounded queues/timeouts, and duplicate behavior. A retransmitted observation must never advance the persistent NCA twice. Clarify when an observation is accepted and its sequence number becomes committed.

Exact debug replay also needs full initial-grid loading or equivalent exact initialization, forced step counts, mask provisioning, and state/trace readback with fragmentation. A 256-byte maximum packet cannot carry the entire 12 KiB grid. Define observation/result timing separately from these debug operations.

Supplying 59 masks from the host is at least 7,552 payload bytes/action: about 655.6 ms at 115,200 baud or 81.9 ms at 921,600 baud using 8N1, before framing. Thus “UART overhead is small” may hold for autonomous-RNG four-observation/two-score operation but not full mask replay. Keep performance mode and verification mode distinct.

Counter widths and clear/snapshot semantics must be explicit. A 32-bit operation counter may cover a single action but not a long episode. The complete performance boundary includes host scaling, framing, transfers and device compute where claimed.

## 8. Relationship to current RTL and directories

`rtl/core/nca_local_rule.sv` is a folded **one-cell delta engine**. Its LANES parameter parallelizes output neurons for that one cell and permits 1–30, not 32. Setting LANES=32 cannot turn it into the proposed 32-column convolution engine.

The new architecture needs separately scheduled convolution and dense stages, row activation storage and interfaces, and a grid scheduler. The existing engine and its tests remain useful as a comparison implementation. Do not silently relabel it as already implementing the new pipeline or delete its passing evidence.

P08 arithmetic logic is reusable in part: nearest-even rounding/saturation and guard addition are parameterized, while MAC/packing interfaces and fixtures have accepted-format assumptions. Width changes must be tested throughout. Counters, elastic interfaces and verification patterns can be reused with explicit limits. Existing synthetic HDL success does not transfer automatically to redesigned modules.

Use the existing repository layout rather than the spec's parallel standalone project skeleton:

| Proposed content | Workspace home |
|---|---|
| Immutable source-paper oracle | `reference/original_nca/` — unchanged |
| New quantization model, exporter, image manifest | `model_export/cartpole/`, with versioned accepted contracts under `sw/cartpole/` |
| Portable arithmetic, row pipeline, scheduler and control | `rtl/core/` |
| FPGA RAM/DSP/clock/serial technology bindings | `rtl/wrappers/fpga/`, `boards/de1_soc/` |
| ASIC-specific replacements | `rtl/wrappers/asic/` |
| Unit, stage, scheduler and full-core benches | `tb/` |
| Host scaling, packets, replay and CartPole integration | `sw/cartpole/` |
| Quartus project, constraints and build orchestration | `flows/fpga/`, board integration directories |
| Measurements and generated-result summaries | `experiments/`, `docs/verification/` |
| Accepted choices, traceability and stage evidence | `docs/decisions/`, `docs/requirements/`, local `docs/status/` |

No new `model/` tree should duplicate P03, and no new `host/` tree should duplicate the existing CartPole interface. Checkpoint bytes and derived ROM images remain local/ignored under the unresolved upstream redistribution boundary. An illustrative `weights.hex` filename in the spec does not authorize publishing the trained tensor contents.

## 9. Stage and gate impact

| Stage/gate | Implication |
|---|---|
| P00–P02 / G1 | Platform, SystemVerilog and portable FPGA/ASIC separation remain applicable. Reuse repository/CI. Preserve later source-distribution decisions rather than restoring an old scaffold. |
| P03 / G2 | No redo and no modifications. This is the authority that corrects the spec's parameter, I/O, marker, schedule and tie details. Historical Hanoi portions do not become active. |
| P04/P05 | Retain historical work; no Hanoi training, automations or model search resumes. |
| E00–E02 / G3E | CartPole, step-synchronized host and no hard wall-clock deadline remain aligned. Changed RNG/reset/input timing must not silently overwrite this contract. |
| P06 | Same model2 remains frozen. New quantized image needs provenance and hash; QAT would require a separate new model freeze. Historical 6/10 remains unchanged. |
| P07 / G4 | Add candidate numerical work and a superseding decision if 16-bit is accepted after validation. Preserve fidelity32 as an accepted historical baseline/comparator. |
| P08 | Reuse portable primitive mechanisms; adapt and verify new widths, MAC mapping and interfaces. Old tests retain their old-format scope. |
| P09 | Extend/refactor into row-stage engines or a sibling implementation. Test lane/address mapping, layer values, tails, stalls and checkpoint vectors; retain the existing folded cell engine as reference. |
| P10 / G5 | The main architectural destination: row lockstep, 32/24/8 allocation, single-grid hazards, banking, buffer ownership, RNG, interfaces and physical evidence. Include this candidate explicitly in comparisons rather than defaulting to old folded/double-buffer assumptions. G5 is still unaccepted. |
| P11 | Integrate state storage, epoch scheduling, residual/postwrites, RNG, host boundary, readout and replay only after compatible arithmetic and architecture contracts exist. |
| P12 | Extend co-simulation to row overlap, randomized stalls, generation hazards, reset mid-epoch, marker semantics, memory collisions and full-state equality after each epoch. |
| P13 | Implement the selected real serial path and host protocol, with vendor wrappers, actual board constraints and transport tests. |
| P14 / G6 | Demonstrate full closed-loop control with the chosen fixed-point model, report censored/failing episodes, latency and physical measurements. No promise to repair a changed numerical policy through RTL. |
| P15 | Evaluate optimization/energy/throughput with matched models, conditions and measurement boundaries. Transcript CPU/GPU speedup and energy numbers are not results. |
| P16 / G7 | Retain ASIC portability; FPGA DSP/RAM choices require wrappers. This spec does not select an ASIC technology or constitute ASIC feasibility evidence. |
| P17 | Release reproducible source and permitted artifacts, preserving model licensing restrictions and distinguishing projections from measurements. |
| P18–P23 / X01–X02 | Remain later Clef/embodied extensions. This import neither authorizes them nor proves their scientific claims. |

The D01–D14 decision list maps as follows:

| Spec decisions | Repository treatment |
|---|---|
| D01 precision | User direction recorded; P07/G4 numerical supersession and validation needed. |
| D02 deadline | Aligned with the accepted step-synchronized deployment; retain it. |
| D03 row lockstep; D04 lanes | G5 architecture choice; P09 stage-engine evidence and synthesis needed. |
| D05 state SRAM; D06 line buffers; D07 banking | G5 ownership/resource proof; P10 implementation and P12 temporal tests. |
| D08 coefficient sharing | P09 exporter/address/port tests; G5 resource confirmation. |
| D09 premade mask; D10 streams | G5 replay/RNG decision, P11 implementation; source equivalence and replacement-statistics boundaries explicit. |
| D11 no epoch overlap; D12 FSM/tags | Compatible with the synchronous contract; detailed P10/P11 safety and liveness proof still required. |
| D13 transport | G5 boundary, P13 physical path; source input timing preserved through the frontend. |
| D14 exact model/layout | Reuse completed P03/P06 identity checks; do not restart source archaeology. |

Traceability updates should append the new candidate/evidence scope to BASE-003/004/005, EMB-004/005/006/007/008/009/010/011, CART-004 and the applicable P06–P09 requirements. New row-layout, intermediate ownership, physical-port and protocol requirements need explicit IDs. Existing “Verified” evidence must not be widened to the new implementation without tests.

## 10. Recommended integration order

1. Prepare a corrected, repository-bound revision/addendum while preserving this imported revision. Resolve all known operator errors above by reference to P03/P06; carry forward the user's hardware preferences.
2. Add a versioned numerical candidate and evidence plan for 16-bit; retain fidelity32 and frozen model2. Accept a superseding arithmetic contract only with the declared validation results.
3. Extend the P09/P10 plan for row-stage arithmetic, real MAC synthesis, intermediate-buffer ports, memory packing and a stall-tested scheduler model. Prepare a G5 packet containing both functional and physical evidence, with unresolved constraints explicit.
4. After the relevant acceptance, integrate P11, then execute P12/P13/P14 in order. Later-stage tests can be designed now without claiming the stages are implemented.
5. Update the ledger and traceability with a migration entry and per-artifact applicability, not by erasing historical completion. Reconcile stale P08/P09 verification summaries with October 20 evidence.

Any authorized update to tracked implementation-package routing/prompts must refresh `governance/implementation-package.sha256` and record that governance change. No such edits were made in this audit. A new spec is not an excuse to bypass the existing gate/evidence structure.

## 11. Checks performed during this audit

| Command / check | Observed result |
|---|---|
| Before/after `Get-FileHash` of imported specification | Identical SHA-256, preserved above. |
| Existing `load_frozen()`, `load_accepted_arithmetic()`, `accepted_format()` | Validated; frozen-by-explicit-user-decision, accepted-G4-fidelity32; 32/F24, 24/F22, accumulator 62. |
| `python -m unittest tb.p09_local_rule.test_support tb.p08_primitives.test_vectors model_export.cartpole.test_fixed_point model_export.cartpole.test_accepted_arithmetic model_export.cartpole.test_export_local -q` | 24/24 passed, 1.243 s, on rerun with temporary-file access. Initial sandbox run had three temporary-file permission errors, not asserted numerical mismatches. |
| `python -m unittest discover -s reference/original_nca/tests -q` | 17/17 passed, 0.930 s. |
| `python -m unittest discover -s sw/cartpole/tests -q` | 12/12 passed, 1.892 s, on rerun with temporary-file access. Initial sandbox run had two temporary-file permission errors. |
| Arithmetic schedule/geometry calculations | 36,080 ideal cycles/epoch; timing, lane address grouping, RAM-width packing and mask-link estimates above independently calculated. |

Total: **53 existing regression tests passed**. These establish consistency of the existing reference/deployment/numerical/test-support infrastructure, not acceptance of the new row pipeline or 16-bit policy. No new 16-bit controller campaign, RTL simulation, synthesis, board run, training, automation, remote push, or stage completion was performed. Local tool discovery found no Icarus, Verilator, Yosys or Quartus executable on PATH; the hosted synthetic result remains separate saved evidence.

Files changed by this task: the moved, byte-preserved architecture specification and this reconciliation report. No accepted ADR, ledger status, hash-bound manifest, implementation package, RTL, or original reference was changed.

## 12. Follow-up user direction and recommended hardware resolutions

The user subsequently selected the more reference-faithful behavior for all three discussed operator discrepancies: post-update observation injection; mandatory rewriting despite a zero update mask; and the raw output-channel-4/5 increments. These are corrections to the imported spec, not changes to the existing Python reference. The user also deferred unresolved hardware implementation choices to the agent's recommendations, while asking why intermediate buffering was needed. The following records concrete design recommendations under that authorization; it is not G4/G5 evidence or completed RTL.

### Intermediate storage explanation and recommendation

The pipeline eliminates the need for two **complete generation grids** through retained old-row snapshots and safe in-place writes. It still needs temporary neural-layer results. With the stated output-at-a-time dense schedules, each consumer rereads those results repeatedly while the producer starts the next row.

Using ideal arithmetic cycle intervals, convolution of row 0 runs at 0–1080, Dense 1 at 1080–1880 and Dense 2 at 1880–2600. Convolution of row 1 runs at 1080–2160. Its first filter result arrives about cycle 1134, while Dense 1 still needs row 0's first-filter results for later output neurons. Sharing one mutable perception array would overwrite live data. Dense 1 row 1 at 2160–2960 similarly overlaps Dense 2 row 0 at 1880–2600.

The recommended implementation gives each boundary two row slots with producer/consumer ownership:

| Boundary | One slot, at 16 bits/scalar | Two-slot capacity |
|---|---:|---:|
| Conv → Dense 1 | 32×20×16 = 10,240 bits = 1.25 KiB | 2.5 KiB |
| Dense 1 → Dense 2 | 32×30×16 = 15,360 bits = 1.875 KiB | 3.75 KiB |

Total activation capacity is 6.25 KiB, adding 3.125 KiB over one slot at each boundary. This is separate from the one 12 KiB grid, three old-state line buffers, and other storage. These are logical bit counts, not inferred M10K allocations. Output deltas also need an owned row holding register/buffer until writeback accepts them.

A producer reserves a free slot before writing, publishes it only after the entire row completes, and a consumer releases it only after its last read. Row/generation tags travel with the slot. Backpressure freezes the entire affected row stage. Never assume alternating slots alone proves ownership under stalls. A different loop order or deeper accumulator structure could reduce explicit activation buffering, but it would change the current schedule and need fresh port/timing proofs. The two-slot implementation is the recommended initial solution for the specified schedule and throughput.

### Remaining concrete recommendations

| Issue | Recommended initial implementation | Required evidence |
|---|---|---|
| State RAM packing | Four banks of 96-bit cell words at 16-bit precision, 256 words/bank. Bank = column mod 4; address = 8×row + floor(column/4). Transfer four cells per beat, eight beats per row into/out of the logical row buffers. | Address round-trip, stalls and physical inference. Simple 256×40 width packing suggests about 12 M10Ks for the state array, versus about 80 for the original wide/shallow organization; neither is a measured fit. Update arbitration/refill timing accordingly. |
| Activation and coefficient ports | Keep the stated lane/output mapping initially. Bank/replicate the row-slot storage to provide its concurrent activation reads; use three coefficient broadcast groups for Dense 1 and one for Dense 2, with Conv broadcasting one coefficient across 32 columns. | Enumerate every simultaneous address; verify against a scalar layer model; inspect actual RAM/register/ROM replication in synthesis. Do not infer ports from capacity alone. |
| Safe in-place writes | Retain tagged three-row old-state buffers, conservative next-row-convolution completion release, explicit SRAM arbitration, and a small owned delta row slot. Prohibit next-epoch launch until every row commits. | Randomized-stall safety/liveness, first/last-row tests, no undefined same-address collisions, and unchanged full-grid states at epoch boundaries. |
| MAC mapping and clock | Retain 32/24/8 as the initial resource target. First synthesize the 16×16/48-bit MAC recurrence and a representative activation/ROM path. Select the core clock from achieved timing rather than assuming 100 MHz. | DSP/ALM mapping, feedback initiation interval, resource use and timing; update cycle estimates if the recurrence needs extra cycles. |
| Randomness | Make exact supplied initial-grid/mask/count replay mandatory. Prefer a source-compatible autonomous generator/sampler for the primary fidelity mode, including the source draw order and 50–59 selection. Treat the spec's xorshift replacement as a separately evaluated optimization, not an automatic source-equivalent substitution. | Source-trace equality for the fidelity mode, reset/stall/draw accounting tests, and separate policy/statistical evidence for any replacement. |
| Mask work skipping | Use synchronous clock enables/operand isolation for masked learned arithmetic, retain fixed row-stage progress, and always execute mandatory postwrites. | Bit-exact comparison including zero masks, output increments and input replacement; power reduction remains unmeasured until hardware evidence exists. |
| Physical transport | Use the framed UART byte interface; prefer a verified 3.3 V USB-UART-to-FPGA-GPIO path for direct core access when the actual board setup permits it. Keep its pins and serial frontend in the board wrapper. | Actual board revision, electrical/pin confirmation, loopback, baud/error tests; use another byte transport wrapper if lab hardware requires it. |
| Protocol/recovery | One outstanding observation; cache completed responses and suppress duplicate transitions; explicit session/reset semantics; busy NACK without state mutation. Add fragmented exact-grid/mask load and readback plus forced step counts for debug. Mid-epoch reset invalidates state until reinitialized. | CRC, malformed/partial frames, retransmits, sequence wrap/session change, resets and exact replay tests. |

The narrower SRAM interface changes the imported eight-bank physical choice while retaining its logical row interface and row-level lockstep. Eight transfer cycles are small relative to 1080 compute cycles, but overlap/arbitration overhead must still be measured. Board fit, memory-port implementation and numerical acceptance remain evidence gates rather than claims created by choosing these recommendations.
