# Requirements-to-Evidence Traceability

This matrix maps governing requirements to implementation artifacts and observed evidence. A requirement marked `Recorded` is captured but not yet implemented or verified. Only measured or directly inspected evidence may advance a requirement to `Verified`.

## Status vocabulary

| Status | Meaning |
|---|---|
| Recorded | Requirement is captured and awaits its implementation stage. |
| In progress | Implementation exists but required evidence is incomplete. |
| Verified | Required evidence exists and has passed the stated check. |
| Blocked | A named dependency prevents progress. |
| Not applicable | The requirement does not apply to the referenced stage/artifact. |

## Bootstrap and process requirements

| ID | Requirement | Source | Planned stage | Evidence | Status |
|---|---|---|---|---|---|
| PROC-001 | Repository artifacts, tests, ADRs, traceability, and the ledger—not chat memory—are authoritative implementation state. | `IMPLEMENTATION_PROGRAM.md`, Purpose | P00 onward | `docs/status/STAGE_LEDGER.md`; this matrix; `docs/decisions/README.md` | Verified for P00 |
| PROC-002 | Work only on the user-requested stage and do not jump ahead. | Builder skill rules 1–2; stage contract | Every stage | P00 ledger boundary and repository inspection | Verified for P00 |
| PROC-003 | Every stage records artifacts, actual commands/results, measurements, ADRs, deviations, limitations, and next prerequisites. | Stage contract, At stage end | Every stage | P00 ledger section | Verified for P00 |
| PROC-004 | Requirements-to-evidence traceability is updated at each stage end. | Implementation program completion contract; stage contract | Every stage | This file, initialized and linked from P00 | Verified for P00 |
| PROC-005 | Architectural, portability, numerical, or scientific-interpretation decisions use ADRs; human-gate ADRs remain unaccepted until the user chooses. | Builder skill rule 10; stage contract | Every applicable stage | `docs/decisions/README.md`; `docs/decisions/ADR-TEMPLATE.md`; accepted `ADR-0001` | Verified through P01/G1 |
| PROC-006 | Report only tests and measurements actually run or observed. | Builder skill stage completion; stage contract | Every stage | P00 command/result and validation records | Verified for P00 |
| PROC-007 | P00 creates no accelerator logic and does not begin P01. | `STAGE_PROMPTS.md`, P00 | P00 | Git/file inspection: only four documentation files created under `docs/` | Verified |

## Scientific and claim requirements

| ID | Requirement | Source | Planned stage(s) | Evidence | Status |
|---|---|---|---|---|---|
| SCI-001 | Treat the fixed-weight NCA as a conventional controlled baseline, never as autopoietic, CEC, or Medium Rosen. | Builder skill; project invariants; audit §§1–4, 17–18 | P00–P17 | Ledger project guardrails | Recorded |
| SCI-002 | Treat the FPGA as substrate; any future organism is the changing runtime organization of participating tiles, links, processes, and capacities. | Project invariants 1; audit §§2, 18 | P18–P23 | Ledger project guardrails | Recorded |
| SCI-003 | Establish functional roles through contextual interventions; do not encode privileged `function_id`, `coalition_id`, `repair_role`, or equivalent runtime labels. | Builder skill; project invariants 4; audit §§6, 11, 18 | P18–P23 | Future architecture review and intervention reports | Recorded |
| SCI-004 | CEC requires reciprocal production or maintenance of efficient-causal capacities inside the organization while material/resource exchange remains open. | Builder skill; project invariants 3 and 6; audit §18 | P18–P23 | Future preregistration and intervention evidence | Recorded |
| SCI-005 | Medium Rosen is separate from CEC: computable microdynamics plus the conjecture that no fixed computable model exhausts evolving functional semantics. | Builder skill; audit §17 | P18–P23 | Future formal argument/source audit, separate from CEC results | Recorded |
| SCI-006 | Report only the strongest demonstrated rung of the claim ladder; do not collapse adjacent levels. | Project invariants, Claim ladder; audit §18.6 | P18–P23 | Future experiment/release reports | Recorded |
| SCI-007 | Preserve the project's stated claim before evaluating it; state mathematical/evidential objections separately. | Audit §17.5 | All claim-bearing stages | Future documentation review | Recorded |

## Baseline architecture and verification requirements

| ID | Requirement | Source | Planned stage(s) | Evidence | Status |
|---|---|---|---|---|---|
| BASE-001 | Host-based Hanoi initially supplies the environment; FPGA performs recurrent NCA computation and action selection. | Project invariants, Baseline 1 | P03, P11, P13–P14 | Future interface specification and hardware evidence | Recorded |
| BASE-002 | Hidden state persists between moves and resets between baseline episodes unless an approved experiment says otherwise. | Project invariants, Baseline 2 | P03, P05–P07, P11–P12 | Future model/RTL traces | Recorded |
| BASE-003 | Use old-epoch reads and new-epoch writes; physical folding must not create raster-order dependence. | Project invariants, Baseline 3 | P03, P10–P12 | Future assertions and equivalence tests | Recorded |
| BASE-004 | The bit-accurate fixed-point model is the golden RTL specification, with exact agreement at declared boundaries. | Project invariants, Baseline 4 | P07–P12 | Future bit-exact regression reports | Recorded |
| BASE-005 | Stochastic schedules are reproducible under fixed seeds or supplied mask traces. | Project invariants, Baseline 5 | P03, P06–P07, P11–P12 | Future deterministic replay tests | Recorded |
| BASE-006 | Keep the technology-independent core free of vendor primitives; isolate FPGA and ASIC technology behind wrappers. | Builder skill rule 4; project invariants, Baseline 6 | P02, P08–P17 | `rtl/core/`, `rtl/wrappers/fpga/`, `rtl/wrappers/asic/`, `boards/de1_soc/`, `config/toolchains.toml`; no RTL behavior exists yet | Verified for P02 structural boundary; behavioral audit awaits RTL stages |
| BASE-007 | Baseline RTL contains no explicit Hanoi solver, move table, recursive algorithm, or oracle-derived state/action ROM. | Builder skill rule 6; project invariants, Baseline 7 | P04, P08–P14 | `scripts/check_oracle_firewall.py`; negative firewall test; P04 evidence report | Verified for P04 repository boundary; must be reverified for later RTL/export artifacts |
| BASE-008 | Parameterize grid dimensions, numerical widths, MAC lanes, epoch count, and relevant memory geometry where verification is not weakened. | Builder skill rule 5 | P03, P07–P12 | Future manifests, elaboration tests, synthesis sweeps | Recorded |
| BASE-009 | Diagnose model, quantization, RTL arithmetic, RTL temporal, interface, and physical-design failures separately. | Builder skill rule 8 | P05–P17 | Future classified regression/bring-up reports | Recorded |

## Clef accommodation requirements

| ID | Requirement | Source | Planned stage(s) | Evidence | Status |
|---|---|---|---|---|---|
| ACC-001 | Keep local transition arithmetic replaceable behind an interface. | Project invariants, Clef accommodation 1 | P09 onward | Future interface ADR and RTL | Recorded |
| ACC-002 | Keep scheduling separate from transition meaning. | Project invariants, Clef accommodation 2 | P10–P12, P18–P21 | Future architecture/specification evidence | Recorded |
| ACC-003 | Keep environment transducers separate from internal functional organization. | Project invariants, Clef accommodation 3 | P11, P13, P18–P22 | Future boundary/interface tests | Recorded |
| ACC-004 | Provide trace, snapshot, deterministic replay, and intervention hooks that observe/perturb but do not organize or repair the system. | Project invariants, Clef accommodation 4; audit §§8, 18 | P11–P14, P19–P22 | Future access-control review and intervention tests | Recorded |
| ACC-005 | Do not assume dynamic Clef topology requires FPGA partial reconfiguration; runtime state may directly gate causal paths. | Project invariants, Clef accommodation 5; audit §16.3 | P01, P18–P21 | `docs/architecture/P01_G1_PLATFORM_TOOLCHAIN_PACKET.md`, section “Why Clef runtime topology does not require FPGA partial reconfiguration”; later RTL tests remain required | Verified for P01 decision scope |
| ACC-006 | For the strongest physical realization, progress from a centralized folded evaluator toward spatial tile/patch engines with locally controlled propagation. | Project invariants, Clef accommodation 6 | P18–P23 | Future G8 ADR, locality proofs, PPA reports | Recorded |

## P00 evidence summary

P00 establishes documentation evidence only. No entry above should be read as evidence that an NCA or Clef mechanism exists. The only fully verified items are the bootstrap/process requirements and the absence of out-of-stage accelerator implementation in P00.

## P01 gate requirements

| ID | Requirement | Source | Evidence | Status |
|---|---|---|---|---|
| P01-001 | Compare two or three current FPGA/toolchain stacks using primary-source evidence for logic, DSP, memory, host connectivity, debug, cost, and availability. | `STAGE_PROMPTS.md`, P01; G1 table | `docs/architecture/P01_G1_PLATFORM_TOOLCHAIN_PACKET.md`, Shortlist and stack sections | Verified |
| P01-002 | Compare open and vendor verification/synthesis options. | `STAGE_PROMPTS.md`, P01 | G1 packet, Verification and synthesis comparison | Verified |
| P01-003 | Preserve a path to portable SystemVerilog and ASIC synthesis. | `STAGE_PROMPTS.md`, P01; BASE-006 | G1 packet and accepted ADR-0001: SystemVerilog core consumed by Quartus and Yosys/OpenROAD with vendor/PDK/memory wrappers isolated | Verified at accepted-policy level; implementation awaits P02 onward |
| P01-004 | Cover effects on baseline schedule/risk, later Clef, and FPGA/ASIC portability. | Stage contract, Human gate packet | G1 packet, Schedule and risk effects | Verified |
| P01-005 | Prepare a recommendation and unaccepted G1 ADR; do not implement the branch before user choice. | Builder skill rule 10; stage contract | `docs/decisions/ADR-0001-platform-toolchain-and-repository-policy.md` | Verified; ADR accepted only after the user's complete G1 decision |
| P01-006 | Do not purchase hardware, create external accounts, or commit to a platform before the human choice. | `STAGE_PROMPTS.md`, P01 | Ledger scope audit and ADR decision chronology | Verified; platform commitment followed explicit user authorization |
| P01-007 | After platform authorization, record the school-provided DE1-SoC, $0 initial hardware spend, and no-cost Quartus as provisional policy; preserve a portable core and defer upgrade until measured evidence justifies it. | User G1 platform decision; BASE-006; BASE-008 | `docs/architecture/DE1_SOC_PROVISIONAL_PLATFORM_AND_BRINGUP.md`; `ADR-0001` decision and validation sections | Verified at planning/decision level; implementation evidence awaits P02-P14 |
| P01-008 | Define what capacity evidence is collected, when the board is re-evaluated, and how a larger FPGA or cluster is considered without silently weakening the accepted model. | User G1 platform decision; stage gates G5, G6, G8 | DE1-SoC guide, “Capacity evidence,” “Upgrade decision policy,” and “Multi-board DE1-SoC policy” | Verified at planning level |
| P01-009 | Provide a safe, revision-aware, non-destructive DE1-SoC acquisition and initial bring-up procedure. | User request; supplied rev. E manual v1.2.2; Terasic resources; Cornell lab workflow | DE1-SoC guide, “Governing board manual,” “Acquisition and first-use checklist,” and “Safety and common failure controls”; supplied PDF SHA-256 `BC78872EDAF95A96E5876172A20EA14EEB01BC736CB01857FBE496FE6EDF348E` | Verified as documented procedure; physical execution awaits board access |
| P01-010 | Complete G1 with a private-first repository, SystemVerilog core, Quartus FPGA backend, open ASIC compatibility lane, and an explicit initial license posture. | User G1 acceptance | Accepted `ADR-0001`; G1 packet outcome; stage ledger | Verified; P01 complete |

## P02 scaffold requirements

| ID | Requirement | Source | Evidence | Status |
|---|---|---|---|---|
| P02-001 | Create the repository scaffold without adding an NCA model or RTL behavior. | `STAGE_PROMPTS.md`, P02 | `scripts/check_scaffold.py`; local smoke output; zero `.sv`/`.svh` files | Verified |
| P02-002 | Preserve the private-first, all-rights-reserved G1 decision. | Accepted ADR-0001 | `LICENSE`; `config/toolchains.toml`; `.gitignore`; repository README; private `ChrChr50/clef-nca-accelerator` remote | Verified |
| P02-003 | Keep later work file-governed by incorporating the implementation package. | Implementation program; user P02 request | Tracked `agent_setup/`; root `AGENTS.md`; `governance/implementation-package.sha256`; six hashes passed | Verified |
| P02-004 | Add dependency locking, formatting/lint configuration, and reproducibility checks. | `STAGE_PROMPTS.md`, P02 | `requirements/ci.lock`; `pyproject.toml`; `.editorconfig`; `.verible-verilog-format`; `scripts/check_reproducibility.py` | Verified for the zero-dependency P02 environment |
| P02-005 | Add smoke CI using the same reproducible entry point as local checks. | `STAGE_PROMPTS.md`, P02 | `.github/workflows/smoke.yml`; `scripts/run_smoke.py`; local smoke gate; GitHub Actions run `35280904093` | Verified locally and on hosted Ubuntu CI |
| P02-006 | Isolate portable core, FPGA technology, ASIC technology, board, and flow boundaries. | `STAGE_PROMPTS.md`, P02; BASE-006 | Canonical `reference/`, `training/`, `model_export/`, `rtl/`, `tb/`, `sw/`, `boards/`, `flows/`, `experiments/`, and `docs/` layout; `config/toolchains.toml` | Verified structurally |
| P02-007 | Keep generated, large, secret, licensed, and proprietary technology artifacts out of Git while retaining concise evidence. | Stage contract; `STAGE_PROMPTS.md`, P02 | `docs/artifacts/RETENTION_POLICY.md`; `.gitignore`; `artifacts/README.md` | Verified at policy/scaffold level |
| P02-008 | Create the private GitHub repository only when authenticated authorization/tooling is available; otherwise provide one missing external step. | `STAGE_PROMPTS.md`, P02 | Authenticated creation of private `ChrChr50/clef-nca-accelerator`; tracked remote branch; hosted run `35280904093` | Verified |

## P03 original-NCA reproduction requirements

| ID | Requirement | Source | Evidence | Status |
|---|---|---|---|---|
| P03-001 | Preserve an isolated original-paper Python reference before any task adaptation. | Revised P03 prompt | `reference/original_nca/`; manifest test rejects task-specific content | Verified |
| P03-002 | Pin authoritative source revision, dependencies, environment, seeds, checkpoints, and license; record unavailable data. | Revised P03 prompt | `provenance.json`, `environment.lock.json`, `checkpoint_hashes.json`, `PROVENANCE.md` | Verified; historical dependency versions/seeds and complete license grant explicitly unavailable |
| P03-003 | Match local update, full step, readout, fixed-checkpoint CartPole rollout, persistence/reset, damage, and stochastic behavior at declared comparison points. | Revised P03 prompt; user acceptance audit | Exact Windows hashes in `golden_vectors.json`; full-array cross-platform vectors in `golden_arrays.npz`; `test_core.py`; `verify_upstream.py`; exact report; independent TensorFlow.js 3.7.0 comparison | Verified: exact hashes on the declared Windows arithmetic runtime; complete-array Windows/Linux comparisons and cross-backend errors use the declared `2e-5` tolerance |
| P03-004 | Attempt empirical longevity, noise, deletion, and damage reproduction with distributions/tolerances. | Revised P03 prompt; paper Tables 1-2 | `run_empirical.py`; `empirical_results.json`; `P03_EMPIRICAL_REPRODUCTION.md` | Verified as bounded attempt across 15 conditions and 3 seeds; 14 condition summaries censored, so exact paper statistics remain unavailable and are not claimed |
| P03-005 | Reproduce documented curriculum, pool behavior, reset operator, and 50-60 recurrent schedule where executable evidence confirms them. | Revised P03 prompt | `training_contract.py`; named persistence/reinitialization and curriculum tests; manifest training/schedule sections | Verified; executable range is 50-59; cross-episode evaluation reset remains an explicit upstream ambiguity |
| P03-006 | Resolve all paper/executable operator and semantic discrepancies. | Revised P03 prompt | `DISCREPANCIES.md`; `operator_manifest.json` | Verified; unresolved historical facts remain labeled gaps |
| P03-007 | Retain a reproducible environment lock and CI test path. | Revised P03 prompt | `requirements/original_nca.lock`, `requirements/ci.lock`, workflow, `environment.lock.json` | Verified for clean-room environment; historical environment unavailable |
| P03-008 | Preserve upstream license boundaries and do not silently redistribute ambiguous artifacts. | P02 retention policy; revised P03 prompt | `.gitignore`; provenance license record; upstream verifier reads local clone | Verified |
| P03-009 | Prepare G2 with immutable original contract and explicit six-action, bounded variable-disk differences. | G2 table; revised P03 prompt | G2 decision record; accepted ADR-0002; user acceptance on 2026-09-19 | Verified; G2 accepted with recommended Option A |
| P03-010 | Do not begin P04 or task-specific training before G2 acceptance. | Revised P03 prompt | Scope audit; no adapter/environment/oracle/training artifacts | Verified |

## P04 Hanoi environment and oracle requirements

| ID | Requirement | Source | Evidence | Status |
|---|---|---|---|---|
| P04-001 | Implement the accepted canonical `N_MAX=8` state, exact 36-value observation order, all goals, and six ordered unmasked actions. | `STAGE_PROMPTS.md`, P04; ADR-0002 | `reference/hanoi/environment.py`; `environment_manifest.json`; environment and exhaustive tests | Verified |
| P04-002 | Make illegal actions deterministic no-ops with separately reported legality, independent of reward/target shaping. | `STAGE_PROMPTS.md`, P04 | `transition`; `StepResult`; no reward API; directed and exhaustive tests | Verified |
| P04-003 | Provide reproducible reset, terminal, move-budget, serialization, and state-hash behavior without selecting G3 policy. | `STAGE_PROMPTS.md`, P04; P05 G3 boundary | SHA-256 counter reset; canonical snapshot/state JSON; hash goldens; episode tests; caller-supplied budget | Verified |
| P04-004 | Implement an independent optimal-distance and complete optimal-action-set oracle for training/evaluation only. | `STAGE_PROMPTS.md`, P04 | `reference/hanoi/oracle.py`; reverse BFS plus independent recurrence | Verified |
| P04-005 | Exhaust all `3^8` states for every goal, all smaller sizes, all actions, legality, inverse consistency, distance monotonicity, ambiguity, and `2^n-1` standard bounds. | `STAGE_PROMPTS.md`, P04 | `test_oracle_exhaustive.py`; 29,520 states; 177,120 actions; P04 evidence report | Verified |
| P04-006 | Prevent oracle modules, tables, distances, and traces from entering model export or synthesized RTL artifacts. | `STAGE_PROMPTS.md`, P04; BASE-007 | `scripts/check_oracle_firewall.py`; positive repository scan; deliberate contaminated-fixture rejection; smoke/CI integration | Verified for current repository and build inputs |
| P04-007 | Preserve the immutable P03 reproduction and do not begin Hanoi training. | P03 downstream contract; `STAGE_PROMPTS.md`, P04 | P03 regression; scope audit; no training/model/RTL behavior added | Verified |

## P05 software controls, training, and G3 requirements

| ID | Requirement | Source | Evidence | Status |
|---|---|---|---|---|
| P05-001 | Preserve the immutable original reference and derive a separate Hanoi adapter/model using the exact 1,916-parameter local graph. | `STAGE_PROMPTS.md`, P05; ADR-0002 | `training/hanoi_nca/{adapter.py,model.py,runtime.py}`; operator-equivalence and parameter-count tests; no diff under `reference/original_nca/` | Verified |
| P05-002 | Use P04 as the sole transition authority and prevent oracle/target/reward data from entering deployable model/export paths. | P04 downstream contract; BASE-007 | `run_experiment.py` calls `HanoiEnv`; expanded firewall; AST import test; no training environment duplicate | Verified |
| P05-003 | Define/test fixed mappings for 36 inputs and six outputs, including collisions, distance, bias, and full index mapping. | `STAGE_PROMPTS.md`, P05 | `layout_v1.json`; `layout.py`; contract tests; P05 verification report | Verified |
| P05-004 | Build a canonical 29,520-case corpus with complete-set targets, terminal treatment, hash identities, coverage, and leakage-safe partitions. | `STAGE_PROMPTS.md`, P05 | `dataset.py`; `experiments/p05/dataset_manifest.json`; corpus test | Verified |
| P05-005 | Explicitly measure and propose normalization, redundancy, score/target scaling, terminal treatment, reward, illegal feedback/loss, budget, recurrent steps, and marker behavior. | G3 requirements | Difference manifest; G3 packet; results budget and 59-step marker probes | Verified as measured proposal; G3 not accepted |
| P05-006 | Implement a conventional control on the identical 36-value/six-action contract. | `STAGE_PROMPTS.md`, P05 | `control.py`; checkpoint/results; 99.962% train, 60.559% seen-n test, 33/72 closed-loop completions | Verified |
| P05-007 | Separately measure adapter/operator regression, six-output signal curriculum, complete-set imitation, coherent persistent-state DAgger, and optional RL disposition. | `STAGE_PROMPTS.md`, P05 | P05 tests; curves and DAgger failure records in `results.json`; RL explicitly not attempted because reward is deferred | Verified as attempted/measured; DAgger failed numerically and rolled back |
| P05-008 | Compare independent-grid sampling with coherent paired trajectories and keep hidden state persistent between moves. | `STAGE_PROMPTS.md`, P05 | `run_experiment.py`; 72 episodes for each mode; per-episode records and summaries | Verified; both modes completed 13/72 in the retained run |
| P05-009 | Record seeds, environments, exact datasets, hashes, pools, schedules, curves, failures, legality, completion/truncation, margins, and stratified results. | `STAGE_PROMPTS.md`, P05 | `experiments/p05/{results.json,dataset_manifest.json,episode_records.json}`; dependency lock; verification report | Verified |
| P05-010 | Re-run P03 and P04 regressions and retain the oracle firewall throughout P05. | `STAGE_PROMPTS.md`, P05 | Final validation: 17 P03, 11 exhaustive P04, 8 P05 tests; smoke and firewall passed | Verified |
| P05-011 | Establish learnability before hardware work without mislabeling random resampling as generalization. | `STAGE_PROMPTS.md`, P05 | Conventional/NCA split metrics; `P05_HYPOTHESIS_A.md`; exact-permutation, coherent-trajectory, probe, and 510-decision evidence | Partially verified: Hypothesis A was implemented and measured, but all acceptance predicates failed; robust NCA performance and persistent stability are not established |
| P05-012 | Prepare G3 with complete differences, host feedback boundary, and a freeze-eligible first model; stop before P06. | `STAGE_PROMPTS.md`, P05 | Proposed ADR-0003; G3 packet; finite candidate hash; no P06 artifacts | At G3; current model is explicitly not functional-freeze-eligible, so recommended Option A requires P05 stabilization |
