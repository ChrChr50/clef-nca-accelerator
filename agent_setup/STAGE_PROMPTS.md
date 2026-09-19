# Sequential Implementation Prompts

Use these prompts one at a time in one persistent implementation task. Replace bracketed values only when the user has already chosen them. The task should use the `clef-accelerator-builder` skill and repository instructions throughout.

## P00 — Bootstrap

> Act as the primary implementation engineer for the Clef/NCA accelerator project. Before changing anything, read the repository `AGENTS.md`, the `clef-accelerator-builder` skill, `Clef_Background_Audit.md` or its repository copy, the implementation program, and the current stage ledger. Inspect the repository and report whether any prior work exists. Establish `docs/status/STAGE_LEDGER.md`, a requirements-to-evidence matrix, and ADR templates if absent. Do not implement accelerator logic yet. Finish by stating the exact prerequisites for P01 and any missing source materials. Treat the fixed-weight NCA as the controlled baseline and full Clef as a later experimentally tested architecture.

## P01 — Platform and toolchain gate

> Research current FPGA boards and toolchains suitable for the complete baseline and later Clef implementation. Include sufficient LUT/logic, DSP, BRAM/URAM, host connectivity, debug support, cost and availability, and a path to portable SystemVerilog and ASIC synthesis. Clarify that runtime-variable Clef topology does not inherently require FPGA partial reconfiguration. Compare open and vendor verification/synthesis options and candidate ASIC flows. Prepare G1 with two or three complete stacks, current primary-source evidence, a recommendation, budget consequences, and an unaccepted ADR. Do not purchase hardware, create external accounts, or commit to a board before my choice.

## P02 — Repository and reproducible scaffold

> Implement the selected repository/toolchain scaffold. Create the GitHub repository under my authenticated account only if authorization and tooling are available; otherwise create the complete local Git repository and give me the single missing external step. Add the agreed license, ignore rules, directory structure, dependency locking, formatting/lint configuration, smoke CI, documentation skeleton, stage ledger, ADR system, and artifact-retention policy. Isolate vendor and ASIC technology wrappers. Run the smoke checks. No NCA model or RTL behavior yet.

## P03 — Exact Python reproduction of the original NCA and G2

> Before adapting anything to Hanoi, create a separately preserved Python reference implementation of the original paper's NCA and reproduce its original CartPole behavior as closely as the available source artifacts permit. Locate and pin the authoritative upstream code revision, dependencies, environment version, seeds, checkpoints, and license; if any required artifact is unavailable, document the gap rather than silently inventing it. Keep this canonical reproduction isolated from all Hanoi-specific changes.
>
> Establish two distinct forms of reproduction. First, require exact algorithmic reproduction: for identical weights, initial grid state, observations, update masks, RNG state, and arithmetic, the local update, complete NCA step, output readout, and fixed-checkpoint rollouts must match the authoritative implementation at declared comparison points. Second, attempt empirical paper reproduction: retrain or evaluate the CartPole controller and repeat the paper's principal longevity, noise, input-deletion, damage, and other relevant experiments, reporting distributions and tolerances rather than claiming bitwise equality for stochastic training. Reproduce the documented curriculum/pool behavior and 50–60-step recurrent control schedule where the upstream implementation confirms them.
>
> Resolve every discrepancy between paper prose and executable tensor shapes, parameter count, perception operation, cell types and channel semantics, activation, padding, stochastic update mask, input injection/clamping, output readout, hidden-state persistence, reset behavior, damage procedure, DQN interface, and recurrent schedule. Preserve raw upstream behavior behind regression tests. Produce `reference/original_nca/`, a reproducible environment lock, provenance record, exact operator tests, fixed golden vectors, checkpoint hashes, an empirical reproduction report, and a machine-readable operator manifest. Only after that reference passes its acceptance criteria may you propose a separate Hanoi adapter/derived model. Prepare G2 with the immutable original contract and the explicit proposed differences for six Hanoi actions and bounded variable-disk input. Stop for my acceptance before P04 or any Hanoi-specific training.

## P04 — Hanoi environment and oracle

> Implement a deterministic Tower of Hanoi environment supporting the accepted bounded configuration, arbitrary legal initial states where agreed, six directed peg actions, explicit legality outcomes, goal selection, episode limits, and reproducible resets. Implement an independent optimal-distance/action oracle for training and evaluation only. Exhaustively test all reachable states for small disk counts, transition legality, shortest distances, ambiguous optimal-action sets, and the `2^n-1` standard-case lower bound. Ensure oracle data cannot enter synthesized RTL artifacts.

## P05 — Software controls, NCA training, and G3

> Establish learnability before hardware work. Derive the Hanoi NCA from the immutable P03 original-paper Python reference through an explicit adapter or clearly documented fork; do not modify the preserved reference implementation. Maintain a machine-readable difference manifest covering every intentional change in inputs, outputs, cell layout, observation injection, action readout, environment schedule, loss, and training procedure while retaining unchanged cellular operators behind shared regression tests. Implement a conventional software control policy using the identical Hanoi observation/action contract, then train the floating-point recurrent NCA. Use the documented signal-propagation curriculum, optimal-action imitation, closed-loop imitation, and optional RL fine-tuning in that order. Preserve hidden state between moves and reset it only at accepted episode boundaries. Add legality-masked operation only as a labeled fallback/ablation. Record seeds, datasets, curves, failure modes, action margins, completion rate, move efficiency, and bounded generalization. Re-run the P03 canonical regressions to prove the original reference remains unchanged. Prepare G3 with measured results and recommend the first model eligible for hardware freeze.

## P06 — Model freeze and manifest

> Freeze the accepted floating-point Hanoi NCA model while preserving an auditable lineage to the P03 original-paper reference. Export weights, biases, exact tensor order, channel layout, coordinates, masks, padding, activations, clamp/write semantics, epoch count, PRNG assumptions, reset policy, checksums, upstream reference revision, and the P05 difference manifest. Produce deterministic golden cases covering one cell, one epoch, one decision, and full episodes. Include compatibility vectors showing that every operator declared unchanged from P03 still produces the same result under the same inputs. Make model identity content-addressable. Add a validation command that rejects inconsistent manifests, tensors, provenance, or undeclared differences.

## P07 — Fixed-point golden model and G4

> Profile the frozen Hanoi model over complete recurrent episodes, including rare state, product, accumulator, activation, delta, score, and margin values. Implement a bit-accurate integer model with declared signed widths, binary points, product widths, accumulator widths, rounding, saturation, and tie behavior. Keep the float-to-fixed transformation separate from the P03/P05 architectural difference manifest: quantization must not silently introduce an architectural change. Evaluate post-training quantization first and quantization-aware training only if needed. Sweep useful mixed-precision candidates and report operator error, saturation, action agreement, completion rate, moves, and long-horizon stability. Where the original and Hanoi models share operators, run the same quantizer and comparison harness against both sets of golden vectors so hardware-facing arithmetic remains traceable to the reproduced reference. Prepare G4 and stop before freezing the RTL numerical contract.

## P08 — RTL foundation

> Implement portable SystemVerilog packages and primitives for the accepted numerical contract: types, signed multiply, wide accumulation, rounding, shifts, saturation, ReLU/linear activation, lane enables, and deterministic comparison/tie behavior. Add lint, unit tests, randomized Python-reference checks, and assertions for overflow assumptions. No neural layer or state grid yet. Keep vendor DSP inference behind normal synthesizable arithmetic or wrappers.

## P09 — Folded local-rule engine and G5 compute portion

> Implement the parameterized output-stationary MAC-lane array, packed weight/bias memories, intermediate register files, layer descriptors, rule-engine controller, and full neighborhood-to-state-delta local rule. Drive its dimensions and operator choices from validated manifests rather than duplicating Hanoi-specific constants. Support variable `MAC_LANES` without changing numerical results. Compare all intermediate activations exactly with the fixed-point model. Run compatibility vectors for the reproduced original operator graph wherever its shape is supported, and document any RTL specialization that prevents original-model execution. Synthesize several lane counts for preliminary area/timing evidence. Prepare the compute portion of G5 without fixing the full memory architecture prematurely.

## P10 — State memory, neighborhood, and G5 completion

> Implement technology-neutral ping-pong state storage, coordinate/address generation, boundary behavior, sequential nine-cell neighborhood loading, static metadata access, and debug readback. Prove old-epoch/new-epoch separation and prevent row-wrap errors. Compare packed-cell and channel-banked mappings using synthesis evidence if the selected FPGA makes the choice consequential. Treat line buffering as a measured optimization, not a baseline requirement. Complete G5 with memory organization, baseline clock target, and host-neutral core protocol.

## P11 — Complete baseline NCA core

> Implement deterministic mask generation, mask-zero copy skipping, cell commit priority, observation injection/clamping, epoch traversal, buffer swap, persistent between-move state, six-action readout, deterministic argmax, performance counters, and the top-level host-neutral request/result interface. Keep the host environment outside the core. Add assertions for address bounds, buffer roles, one write per cell per epoch, one mask advancement per cell, completion bounds, and valid/busy protocol.

## P12 — Exact co-simulation and regression

> Build the complete verification ladder: arithmetic, layer, local rule, neighborhood, one cell, one epoch, multi-epoch, one decision, and full Hanoi episode. Drive RTL and the fixed-point model with identical initial state and mask traces. Require bit-exact equality at declared boundaries and compare hidden state as well as final actions. Preserve three separately named regression suites: canonical P03 original-NCA Python reproduction tests, P05/P06 floating-point Hanoi derivative tests, and P07-to-RTL fixed-point equivalence tests. Add cross-lineage compatibility tests for every operator declared unchanged. Add directed corner tests, seeded randomized tests, functional coverage, failure classification, concise CI regressions, and longer nightly/manual regressions. A failure in the original suite must never be waived merely because the Hanoi model or RTL succeeds.

## P13 — FPGA platform integration

> Add the selected board wrapper, clock/reset adaptation, memory mapping, host protocol, constraints, debug access, and software driver. Preserve the technology-neutral core unchanged. Implement staged hardware self-test modes for registers, memory, PRNG, MAC, rule, cell, epoch, and complete decision. Build the bitstream and report timing/resource results; do not call bring-up complete without physical-board evidence.

## P14 — FPGA bring-up and G6

> Bring up the physical FPGA in increasing stages. Reproduce golden vectors in hardware, verify deterministic checksums, then run closed-loop Hanoi episodes. Record tool versions, bitstream identity, board identity, clock, temperatures if available, cycle counters, actions, failures, and host logs. Diagnose model, quantization, RTL, timing, and interface failures separately. Prepare G6 and preserve a reproducible demonstration package.

## P15 — PPA and numerical optimization

> Starting only from the signed-off baseline, sweep MAC lanes, pipeline depth, weight/state precision, mixed precision, clock enables, operand isolation, weight-memory packing, neighborhood/compute overlap, optional line buffering, and NCA epochs per action. Retrain only when a model-level optimization requires it and keep every comparison traceable to a named model, difference manifest, quantization manifest, and hardware configuration. Continue running the canonical P03 reference regressions and cross-lineage operator tests so optimization cannot silently redefine the NCA. Report Pareto frontiers for FPGA resources, frequency, latency, power/energy estimates, completion rate, moves, time, and energy per solved puzzle. Do not claim superiority to the explicit Hanoi algorithm.

## P16 — ASIC portability and G7

> Audit the core for synthesizable portable SystemVerilog, resets, inferred memories, latches, clock gating intent, test access, and vendor dependencies. Add ASIC memory wrappers and a small independently testable configuration if full-grid SRAM macros are unavailable. Run lint, synthesis, timing, area, and power with realistic switching activity in the selected technology. Prepare G7 covering PDK/library, SRAM, clock/voltage corners, DFT, shuttle constraints, and the exact meaning of tapeout for this project.

## P17 — NCA physical implementation and release

> Complete the strongest authorized ASIC endpoint: synthesis, floorplan, placement, CTS, routing, extraction, timing/power signoff, DRC/LVS, and GDS where the toolchain permits. Preserve reports at every checkpoint and clearly distinguish estimated, post-route, tapeout-ready, submitted, fabricated, and tested states. Freeze interfaces, tag the NCA baseline release, and archive the P03 original reproduction, upstream provenance, P05 architectural difference manifest, frozen Hanoi model, fixed-point manifest, RTL configuration, golden vectors, and regression results as one traceable release chain. Document limitations and distinguish reproduction fidelity from new Hanoi results. Do not begin Clef changes on the baseline release branch.

## P18 — Clef transition specification and G8/G9

> From the frozen NCA baseline, create a separate Clef development branch and a requirements specification for the exact transition. Define the runtime tile and edge state, candidate local substrate laws, physical tile versus patch folding options, local scheduling, resource boundary, decay, eligibility, plasticity, topology, recruitment, persistence, prohibited global credit/repair paths, and intervention observables. Specify matched controls and the claim ladder. Prepare G8 and G9; do not implement the architecture until I accept both.

## P19 — Spatial Clef substrate

> Implement the accepted physical tile/patch mesh without task-specific functions. Replace centralized neighborhood loading with neighbor ports whose `g` and `w` states directly gate causal propagation. Implement local current/next state or accepted elastic handshakes, deterministic replay, local schedulers, sensor/action transducer boundaries, snapshots, trace collection, and damage injection. Verify locality and prove disabled edges block influence. Do not add resource-based adaptation yet.

## P20 — Resource, eligibility, and local plasticity

> Implement local resource accounting, activity/maintenance costs, bounded neighbor resource transfer, environmental boundary inflow, eligibility traces, and locally modulated updates of accepted `w`/`theta` variables. No global reward may directly write internal organization. Prove resource accounting, locality, determinism, decay behavior, and the absence of forbidden global credit paths. Compare against fixed and globally rewarded controls.

## P21 — Dynamic topology, recruitment, and persistence

> Implement accepted structural dynamics for `g`, coupling maintenance/decay, dormant substrate recruitment, release, and persistent operation across Hanoi puzzle changes. Do not implement a semantic membership controller or coalition registry. Membership must be reconstructed observationally from reciprocal causal participation. Add interventions for edge loss, tile loss, resource isolation, and removal of candidate maintaining processes. Verify that the experimental supervisor observes and perturbs but does not organize or repair.

## P22 — Continuous Hanoi coupling and closure experiments

> Couple the Clef mesh continuously to the bounded Hanoi environment through passive sensor, action, and resource transducers. Do not reset the organism between ordinary puzzles. Run preregistered matched controls and reconstruct functional coalitions from intervention effects rather than RTL labels. Test functional migration, degeneracy, reciprocal maintenance, resource transport dependence, causal-path maintenance, recruitment after damage, and external-dependence audits. Report the strongest supported claim level; task success or repair alone must not be called CEC.

## P23 — Clef optimization, physical realization, and bounded release

> Optimize only mechanisms that survived the closure experiments. Characterize FPGA and ASIC PPA, communication locality, tile/patch scaling, resource overhead, recovery cost, and task competence. Complete the authorized physical-design endpoint, release reproducible traces and intervention analyses, and state precisely whether the result is an adaptive mesh, functionally endogenous system, candidate CEC organization, or something weaker. Treat Medium Rosen as a separate conjecture requiring its own mathematical argument and primary-source audit.
