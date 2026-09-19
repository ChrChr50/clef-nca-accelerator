# Clef/NCA Accelerator Stage Ledger

This file is the persistent authority for implementation-stage status. Chat history is not an implementation record. Update this ledger and `docs/requirements/REQUIREMENTS_TRACEABILITY.md` at the end of every stage.

## Project guardrails

- The guaranteed first release is a conventional fixed-weight Tower-of-Hanoi neural cellular automata (NCA) accelerator.
- The NCA baseline is a controlled engineering ancestor of Clef. It is not autopoietic, closed to efficient cause (CEC), or Medium Rosen.
- Full Clef is a later spatial, locally plastic, resource-limited, structurally reconfigurable research architecture. Claims about it must follow the claim ladder and be supported by interventions.
- The FPGA is substrate; a future organism, if demonstrated, is the changing runtime organization of participating tiles, links, processes, and capacities.
- The repository must not contain an explicit Hanoi solver in baseline RTL or semantic runtime labels for functions, coalitions, or repair roles.

## Stage index

| Stage | Scope | Status | Human gate |
|---|---|---|---|
| P00 | Bootstrap and governing context | **Complete** | None |
| P01 | Platform and toolchain research | **Complete — G1 accepted** | G1 accepted |
| P02 | Repository and reproducible scaffold | **Complete** | None |
| P03 | Exact original NCA reproduction | **Complete - G2 accepted** | G2 accepted |
| P04 | Hanoi environment and oracle | **Complete** | None |
| P05 | Software controls and NCA training | **At G3 — Hypothesis A negative** | G3 |
| P06 | Model freeze and manifest | Not started | None |
| P07 | Fixed-point golden model | Not started | G4 |
| P08 | RTL foundation | Not started | None |
| P09 | Folded local-rule engine | Not started | G5 (compute portion) |
| P10 | State memory and neighborhood | Not started | G5 (completion) |
| P11 | Complete baseline NCA core | Not started | None |
| P12 | Exact co-simulation and regression | Not started | None |
| P13 | FPGA platform integration | Not started | None |
| P14 | FPGA bring-up | Not started | G6 |
| P15 | PPA and numerical optimization | Not started | None |
| P16 | ASIC portability | Not started | G7 |
| P17 | NCA physical implementation and release | Not started | None |
| P18 | Clef transition specification | Not started | G8 and G9 |
| P19 | Spatial Clef substrate | Not started | None |
| P20 | Resource, eligibility, and plasticity | Not started | None |
| P21 | Dynamic topology and persistence | Not started | None |
| P22 | Continuous Hanoi coupling and closure experiments | Not started | None |
| P23 | Clef optimization and bounded release | Not started | None |

## P00 — Bootstrap

### Status

- **Complete** on 2026-09-17.
- Branch/commit: unborn local branch `master`; repository has no commits.
- Human gate: none.

### Acceptance criteria

- [x] Read the implementation program and P00 prompt completely.
- [x] Read the project skill, project invariants, and stage contract completely.
- [x] Read `audit/Clef_Background_Audit.md` completely as governing project background.
- [x] Check for a repository-root `AGENTS.md` and a pre-existing stage ledger.
- [x] Inspect repository files, Git state, existing code, tests, reports, ADRs, and uncommitted changes.
- [x] Create a persistent stage ledger.
- [x] Create requirements-to-evidence traceability.
- [x] Create an ADR index and reusable ADR template.
- [x] Do not implement accelerator logic or begin P01.
- [x] Record P01 prerequisites, absent inputs, limitations, and observed validation results.

### Repository state found

- Git is initialized, but there are no commits and all present project files are untracked.
- No repository-root `AGENTS.md` exists. `agent_setup/AGENTS.template.md` is available for the later repository scaffold.
- No prior ledger, requirements matrix, ADRs, implementation code, RTL, verification suite, synthesis reports, or implementation measurements existed.
- Prior research/background work does exist: the governing audit and its source inventories, the implementation package, proposal documents, extracted/rendered research material under `tmp/`, and audit/rendering helper scripts under `tools/`.
- Those prior materials were preserved without modification.

### Artifacts

- `docs/status/STAGE_LEDGER.md`
- `docs/requirements/REQUIREMENTS_TRACEABILITY.md`
- `docs/decisions/README.md`
- `docs/decisions/ADR-TEMPLATE.md`

### Commands run and observed results

| Purpose | Command | Result |
|---|---|---|
| Inspect required files | `Get-Item` and `Get-Content -Raw` over the implementation package and audit | Pass; all six user-listed governing files were present and read completely |
| Inspect repository | `git status --short --branch`, `rg --files`, and recursive directory listings | Pass; unborn `master`, no commits, prior materials identified, no existing `docs/` tree |
| Locate repository instructions | recursive search for `AGENTS.md` | Pass; no repository-root or nested `AGENTS.md` found before P00 creation |
| Validate P00 artifacts | PowerShell existence/content checks recorded after creation | Pass; see validation result below |

### Quantitative measurements

- 24 implementation stages registered: P00–P23.
- 4 persistent P00 documentation artifacts created.
- 0 accelerator logic, model, RTL, testbench, board, or ASIC-flow files created.
- 0 architectural decisions accepted; no ADR was required beyond establishing the template and index.

### ADRs

- None accepted or proposed in P00. Documentation templates do not select an accelerator architecture.

### Deviations from plan

- The P00 prompt asks to read repository `AGENTS.md`, but none exists. The supplied `agent_setup/AGENTS.template.md` was inspected and left for P02 rather than silently installing repository-wide instructions during P00.
- No prior stage ledger existed to read; this file establishes it.

### Known limitations and missing source materials

- The background audit explicitly does not certify a complete reread or scientific validation of every historical source. Its §15 coverage gaps remain open.
- Several source paths in `audit/source_index.md` point outside the repository (for example, the original archive under the user's Downloads directory); the audit and inventories are present, but the complete authoritative source corpus is not normalized into this repository.
- The authoritative upstream executable NCA implementation, its exact version/commit, and its license/provenance package are not present. These become necessary for P03, not P01.
- No selected FPGA board/family, acceptable proprietary tool policy, budget, license, repository visibility, ASIC target/PDK, or hardware inventory is recorded yet.
- Current board availability, pricing, and tool support evidence is not local and must be obtained from current primary sources in P01.

### Exact prerequisites for P01

P01 may start only when the user explicitly requests P01. Its work must then:

1. Preserve this P00 record and remain limited to research and the G1 decision packet.
2. Use current primary-source evidence for board resources, I/O, debug support, price/availability, and tool capabilities.
3. Elicit or clearly expose at G1 the unresolved user choices: repository visibility, project license, budget, board/family, and acceptable proprietary tools.
4. Compare two or three complete FPGA/verification/ASIC toolchain stacks, including portability consequences and the fact that runtime-variable Clef topology does not inherently require FPGA partial reconfiguration.
5. Produce an unaccepted G1 ADR and stop without purchasing hardware, creating external accounts, or committing to a platform.

P01 is ready to be requested. The unresolved choices above are outputs of its gate packet rather than blockers to beginning its research.

### Validation result

P00 documentation validation passed. This is a documentation/bootstrap check only; no model, RTL, synthesis, or hardware test was applicable or run.

## Next-stage boundary

At P00 completion, the next permitted prompt was P01 and no platform work had begun.

## P01 — Platform and toolchain gate

### Status

- **Complete; G1 accepted** on 2026-09-17.
- Branch/commit: unborn local branch `master`; repository has no commits.
- Human gate: **G1 accepted**, selecting repository visibility, initial licensing posture, budget, FPGA family/board, RTL/tool portability policy, and acceptable proprietary tools.
- P02 is ready to be requested but has not begun.

### Acceptance criteria

- [x] Research current FPGA boards and toolchains using primary-source evidence.
- [x] Compare two or three complete stacks for baseline delivery and later Clef work.
- [x] Cover logic, DSP, BRAM/URAM, host connectivity, debug, cost/availability, portable SystemVerilog, and ASIC synthesis implications.
- [x] Compare open and vendor verification/synthesis options and candidate ASIC flows.
- [x] State explicitly that runtime-variable Clef topology does not inherently require FPGA partial reconfiguration.
- [x] Prepare the complete G1 decision packet with evidence, schedule/risk, Clef consequences, portability consequences, and a recommendation.
- [x] Create an unaccepted G1 ADR.
- [x] Update the ledger and requirements traceability with observed results.
- [x] Do not purchase hardware, create external accounts, select a platform before the user's decision, or begin P02.
- [x] After the user's partial G1 decision, record DE1-SoC as the provisional platform without accepting the remaining G1 fields.
- [x] Define measured capacity checkpoints, upgrade triggers, clustering caveats, and a non-destructive acquisition/bring-up sequence.
- [x] Accept private-first GitHub visibility and a conservative all-rights-reserved posture until release review.
- [x] Accept synthesizable SystemVerilog for the portable core, with Quartus/Cyclone V and Yosys/OpenROAD compatibility.
- [x] Accept ADR-0001 and close G1 without creating a repository, installing tools, purchasing hardware, or beginning P02.

### Artifacts

- `docs/architecture/P01_G1_PLATFORM_TOOLCHAIN_PACKET.md`
- `docs/architecture/DE1_SOC_PROVISIONAL_PLATFORM_AND_BRINGUP.md`
- `docs/decisions/ADR-0001-platform-toolchain-and-repository-policy.md` (accepted)
- `docs/decisions/README.md` (ADR index updated)
- `docs/requirements/REQUIREMENTS_TRACEABILITY.md` (P01 evidence added)
- `docs/status/STAGE_LEDGER.md` (this record)

### Commands run and observed results

| Purpose | Command/tool | Result |
|---|---|---|
| Re-read stage governance | `Get-Content -Raw` on skill, invariants, stage contract, and ledger | Pass; G1 identified before research |
| Inspect repository state | `git status --short --branch` plus recursive docs/report/test/ADR listing | Pass; P00 artifacts preserved; no implementation or tests found |
| Check host tools | PowerShell `Get-Command` and version probes | Git 2.53.0.windows.3 found; Python, Verilator, Yosys, nextpnr-ecp5, Icarus, Vivado, and Quartus not found on `PATH` |
| Current primary-source research | Web queries and direct-source review for AMD, Digilent, Terasic, Altera, Lattice, Verilator, cocotb, YosysHQ, OpenROAD, SkyWater, Synopsys, and Cadence | Pass; source URLs and retrieval date retained in G1 packet |
| Validate P01 documentation | PowerShell artifact/heading/link/status/scope checks | First run failed because its broad file filter counted the pre-existing `audit_sources.py`; corrected P01/docs-scoped run passed with 27 unique source URLs and 0 implementation files under `docs/` |
| Research DE1-SoC amendment | Current Terasic board resources, then-available official rev. F/G manual v2.0.4, Altera Cyclone V resource/tool/licensing documentation, and Cornell HPS/Linux notes | Pass; board capacity, current Quartus support, revision-sensitive legacy examples, and lab workflow recorded; subsequently reconciled against the user-supplied rev. E manual below |
| Record partial G1 decision | Updated G1 packet, ADR-0001, DE1-SoC guide, ledger, ADR index, and traceability | Pass; provisional board accepted without beginning P02 or accepting unrelated G1 fields |
| Validate DE1-SoC amendment | PowerShell existence/required-section checks plus `rg` scope and consistency scan | First status check failed because it required `DE1-SoC` on the ADR status line rather than anywhere in the accepted decision; corrected content-aware check passed for ADR, ledger, packet, and traceability, with all required guide sections present and 0 files in future P02+ implementation directories |
| Reconcile supplied rev. E manual | `pypdf` metadata/full-page text scan, targeted extraction, SHA-256, `pypdfium2` rendering, and visual review of PDF pages 8, 13, 14, and 102 | Pass; 115 pages/128,865 extracted characters inspected programmatically; connector layout, SW10/MSEL table, JTAG/flash distinction, and HPS-FPGA setup visually confirmed; guide updated for rev. E and temporary page renders removed after review |
| Accept G1 and close P01 | Updated ADR-0001, G1 packet, DE1-SoC guide, ADR index, ledger, and traceability; ran PowerShell content assertions plus `rg` stale-status/scope checks | Pass; 12 decision/status assertions passed, no stale gate language remained, no `LICENSE` was created, and 0 P02+ implementation files were present |

### Quantitative measurements

- 3 shortlisted complete FPGA stacks compared.
- 1 additional fully open FPGA flow considered but not shortlisted as the sole platform.
- Board list prices observed: $249 KV260 plus $25 official supply; $577 Nexys Video; $225 DE10-Nano ($190 academic); prices exclude tax/shipping and are not purchase quotes.
- 3 FPGA implementation lanes compared: Vivado, Quartus, and Yosys/nextpnr/Trellis.
- 4 common open verification components assessed: Verilator, cocotb, SymbiYosys, and Yosys.
- 2 ASIC-flow classes assessed: open exploratory OpenROAD/public-PDK flow and commercial/foundry signoff flow.
- 27 unique source URLs retained in the G1 packet.
- 0 synthesis, simulation, implementation, power, timing, or hardware measurements run because no RTL or model exists, the lab board has not been physically inspected, and the accepted toolchain has not been installed.
- DE1-SoC planning baseline added: 85K logic elements/32,070 ALMs, 87 variable-precision DSP blocks/174 18x18 multipliers, 3,970 Kbit M10K plus 480 Kbit MLAB, 1 GB HPS DDR3, and 64 MB FPGA SDRAM.
- 1 human-gate ADR accepted.
- 0 external repositories created, 0 tools installed, 0 hardware purchases made, and 0 P02 implementation files created.

### Final G1 decision

- **Accepted platform field:** school-provided DE1-SoC as the provisional baseline development/synthesis target, with a measured re-evaluation at G5 and before P13.
- **Accepted budget/tool fields:** $0 initial FPGA hardware spending and no-cost Quartus allowed; paid tools and hardware purchases remain unauthorized.
- **Deferred:** any larger FPGA purchase, multi-board cluster, final baseline board, and full-Clef physical platform.
- **Accepted RTL/portability:** synthesizable SystemVerilog core shared by Quartus and the open Yosys/OpenROAD ASIC exploration lane; technology-specific resources remain in wrappers.
- **Accepted repository visibility:** private GitHub initially.
- **Accepted initial licensing posture:** all rights reserved during private development; no open-source license or public release until an institutional/provenance/patent/claim review approves it.

### ADRs

- `ADR-0001` is **Accepted**. No platform-specific implementation has begun.

### Deviations from plan

- The user requested completion without naming an open-source license. The reversible, rights-preserving default is all rights reserved during private development. This grants no public reuse rights and must be revisited before publication.

### Known limitations

- Exact board fit cannot be established before the operator graph, grid, numerical widths, and microarchitecture are frozen and synthesized in later stages.
- Price and stock evidence is time-sensitive and must be rechecked before any purchase.
- Vendor tools and open HDL tools were not available on the current `PATH`; no implementation or license behavior was tested locally.
- The open SKY130 PDK is explicitly an experimental preview, so the open ASIC path is for portability and comparative evidence, not foundry signoff.
- Repository licensing is a policy recommendation, not legal advice; institutional and upstream-source obligations remain unknown.
- The accepted all-rights-reserved posture is not a substitute for institutional or legal review.
- The exact lab board revision, supplied accessories, supported Quartus release, HPS image, permissions, network policy, and availability have not yet been physically inspected.
- The supplied manual is rev. E v1.2.2 and resides outside the repository in the user's Downloads directory; its checksum is recorded, but it was not copied into the repository. The actual lab board revision still must be matched before following revision-sensitive steps.

### G1 outcome

- G1 is accepted and no additional P01 decision is required.
- The repository remains private and all rights reserved until a later accepted release/licensing decision.
- Open ASIC compatibility means Yosys/OpenROAD portability and exploratory PPA checks; it does not select a final PDK or claim foundry signoff.

### Next-stage prerequisites

- P02 may begin only when the user explicitly requests it.
- P02 must create a private-first scaffold, use `.sv` for RTL, configure Quartus and Yosys/OpenROAD compatibility boundaries, and preserve all-rights-reserved status without adding an open-source license.
- External GitHub repository creation remains an action for P02 and requires the user's P02 request plus available authenticated tooling.
- Hardware purchase remains unauthorized unless separately justified and approved.

P02 has **not** begun. No hardware was purchased, no external account or repository was created, no tool was installed, and no platform-specific source or constraints were added.

## P02 — Repository and reproducible scaffold

### Status

- **Complete** on 2026-09-17.
- Branch: `codex/p02-repository-scaffold`; initial scaffold commit `586c650`; canonical-layout commit `343bc51`; hosted-CI update commit `d59d900`.
- Human gate: none.
- External status: private repository created at `https://github.com/ChrChr50/clef-nca-accelerator`; branch pushed and hosted smoke CI verified.

### Acceptance criteria

- [x] Create the accepted private-first, all-rights-reserved repository scaffold.
- [x] Add repository instructions, ignore/attribute rules, formatting/lint configuration, dependency locking, documentation skeleton, and artifact-retention policy.
- [x] Incorporate the complete implementation package so later stages remain file-governed.
- [x] Create separate portable-core, FPGA-wrapper, ASIC-wrapper, board-integration, FPGA-flow, and ASIC-flow boundaries.
- [x] Add one local/CI smoke entry point and run its scaffold and reproducibility checks.
- [x] Preserve the P00 ledger, traceability matrix, and P01 ADR system.
- [x] Add no NCA model, SystemVerilog behavior, board logic, or later-stage implementation.
- [x] Create and push the private GitHub repository after authenticated access became available.

### Artifacts

- Repository policy: `AGENTS.md`, `README.md`, `LICENSE`, `.gitignore`, `.gitattributes`, `.editorconfig`, `.verible-verilog-format`, and `pyproject.toml`.
- Reproducibility: `requirements/ci.lock`, `config/toolchains.toml`, `governance/implementation-package.sha256`, and `scripts/{check_scaffold.py,check_reproducibility.py,run_smoke.py}`.
- CI: `.github/workflows/smoke.yml`.
- Retention policy: `docs/artifacts/RETENTION_POLICY.md` and `artifacts/README.md`.
- Canonical source layout: `reference/`, `training/`, `model_export/`, `rtl/`, `tb/`, `sw/`, `boards/`, `flows/`, `experiments/`, and `docs/`.
- Additional boundaries: `tests/`, `rtl/core/`, `rtl/wrappers/{fpga,asic}/`, `boards/de1_soc/`, `flows/fpga/quartus/de1_soc/`, `flows/asic/openroad/`, and `third_party/`.
- Governing package retained verbatim: `agent_setup/`.

### Commands run and observed results

| Purpose | Command/tool | Result |
|---|---|---|
| Inspect P02 inputs and repository | `Get-Content -Raw`, `rg --files`, recursive file listings, `git status --short --branch`, Git configuration/tool probes | Pass; P00/P01 artifacts and prior project files preserved; repository had no commits; GitHub CLI/token and HDL/vendor tools were absent |
| Protect governing package | SHA-256 over all six files under `agent_setup/` | Pass; six hashes recorded in `governance/implementation-package.sha256` |
| Create scaffold | `apply_patch` | Pass; policy, structural, CI, smoke, and retention files created without NCA/RTL behavior |
| Run local smoke gate | bundled Python 3.12.14: `python scripts/run_smoke.py` | Pass; scaffold and reproducibility checks both passed |
| Initialize repository history | `git switch -c codex/p02-repository-scaffold`, `git add --all`, and `git commit` | Pass; root commit `586c650`, 58 files, 10,496 inserted lines |
| Check GitHub authorization | GitHub CLI/token probes plus background navigation to `https://github.com/new` | Initial check found no CLI/token and a signed-out browser; resolved after the user authenticated the browser session |
| Audit stage boundary | `rg --files -g '*.sv' -g '*.svh'` and scaffold check | Pass; zero RTL source files and no NCA model were created |
| Correct canonical source layout | `apply_patch`, followed by `python scripts/run_smoke.py` and exact-directory assertions | Pass; ambiguous P02 placeholders replaced by the ten requested top-level source directories; support/governance directories retained |
| Create private GitHub repository | Authenticated GitHub web UI | Pass; empty private repository `ChrChr50/clef-nca-accelerator` created without generated files |
| Connect and push remote | `git remote add origin https://github.com/ChrChr50/clef-nca-accelerator.git` and `git push --set-upstream origin codex/p02-repository-scaffold` | Pass; local branch tracks its private GitHub branch |
| Verify hosted smoke CI | GitHub Actions run `35280904093` at commit `d59d900` | Pass; `repository-smoke` completed successfully in 6 seconds, total run 9 seconds, with no annotation warning shown |

### Quantitative measurements

- 16 required scaffold files checked.
- 20 required structural directories checked, including all 10 canonical top-level source directories.
- 6 governing implementation-package files protected by SHA-256.
- 0 third-party Python dependencies in the P02 smoke environment.
- 0 SystemVerilog source files, NCA models, board logic files, synthesis runs, or hardware measurements.
- 1 CI workflow using the same smoke entry point as local validation.
- 58 files captured in the initial local commit; generated `tmp/` material excluded by policy.
- 1 private GitHub repository created, 1 branch pushed, and 1 clean hosted smoke run verified.
- 0 external P02 setup items remain.

### ADRs

- No new ADR was required. P02 implements accepted `ADR-0001` without changing its platform, portability, visibility, or rights policy.

### Deviations from plan

- GitHub was initially unavailable because the browser was signed out and no CLI/token existed. After the user authenticated, the private repository was created and the branch was pushed.
- The first hosted run passed but warned that `actions/checkout@v4` and `actions/setup-python@v5` used deprecated Node.js 20. They were upgraded to the current official Node.js 24-compatible `@v7` majors; the follow-up hosted run passed without that annotation.
- The P02 CI environment intentionally has no third-party Python packages. Its lock file records an empty dependency set; HDL/model dependencies will be pinned only when their authorized stages introduce them.

### Known limitations

- Hosted CI verifies only the repository scaffold and governance/reproducibility contract; HDL/model tests do not yet exist and were not run.
- Quartus, Verilator, cocotb, Yosys, SymbiYosys, and OpenROAD are policy selections or later-stage dependencies, not installed or validated in P02.
- The all-rights-reserved notice is a conservative project posture, not legal advice or a substitute for institutional/provenance review.
- Exact lab board revision, Quartus build, driver, HPS image, permissions, and access rules still require physical/lab confirmation before platform bring-up.

### External completion

The repository is private at `https://github.com/ChrChr50/clef-nca-accelerator`. The P02 branch tracks `origin/codex/p02-repository-scaffold`, and GitHub Actions smoke run `35280904093` passed. No external P02 step remains.

### Next-stage prerequisites

- P03 may begin only after the user explicitly requests it.
- Before importing an upstream NCA implementation in P03, identify an immutable revision and verify its provenance/license; keep it isolated under `third_party/`.
- Do not add RTL behavior before the authorized RTL stages.

P02 created no NCA model or RTL behavior and did not begin P03.

## P03 - Exact original NCA reproduction and G2

### Status

- **Complete; G2 accepted** on 2026-09-19.
- **P03 deliverables accepted by the user** on 2026-09-19 after an explicit
  exact/empirical reproduction audit.
- Branch: `codex/p03-original-nca-reproduction`; implementation commit `770b882`;
  G2 acceptance commit `5665cee`; P03 acceptance-audit evidence commit `277ffa1`;
  cross-platform CI repair commit `50f4a7e`.
- Human gate: **G2 accepted** on 2026-09-19. The user selected recommended
  Option A without modification. P04 has not begun.

### Acceptance criteria

- [x] Read the current ledger, accepted ADR-0001, stage prompt, project skill,
  invariants, and stage contract before implementation.
- [x] Inspect the complete attached 14-page paper, including rendered figures,
  tables, and algorithms.
- [x] Pin the authoritative local upstream revision, source artifacts,
  checkpoints, environment evidence, seeds, and license evidence or explicit gaps.
- [x] Create an isolated clean-room Python reference under
  `reference/original_nca/` with no Hanoi behavior.
- [x] Lock executable shapes, parameters, padding, activation, mask, I/O,
  readout, persistence, reset, damage, DQN, curriculum/pool, and recurrent schedule.
- [x] Add exact operator tests and fixed synthetic and checkpoint golden vectors.
- [x] Attempt the principal empirical CartPole conditions and report bounded
  distributions and historical-reproduction blockers without claiming bitwise
  stochastic equivalence.
- [x] Add a reproducible environment lock and CI coverage.
- [x] Update traceability, ADR index, governance hashes, and this ledger.
- [x] Prepare an unaccepted G2 packet and ADR; do not begin P04 or training.
- [x] Record the user's G2 acceptance, accept ADR-0002, close traceability, and
  preserve the boundary before P04.

### Artifacts

- Clean-room package: `reference/original_nca/{core.py,cartpole.py,experiment.py,training_contract.py}`.
- Machine-readable contract: `reference/original_nca/operator_manifest.json`.
- Provenance and locks: `provenance.json`, `checkpoint_hashes.json`,
  `environment.lock.json`, `requirements/original_nca.lock`, and updated
  `requirements/ci.lock`.
- Exact evidence: `reference/original_nca/golden/golden_vectors.json`, unit tests,
  generation tool, and upstream verifier.
- Cross-platform exact-boundary evidence:
  `reference/original_nca/golden/golden_arrays.npz` (50,555 bytes; SHA-256
  `ABCB31EDF5A88CD7A93276D168A3A382674205054842F56722792D5FDE9BA099`).
- Empirical evidence: `reference/original_nca/empirical_results.json`, retaining
  per-seed outcomes, action hashes, runtime versions, and censoring flags.
- Reports: `PROVENANCE.md`, `DISCREPANCIES.md`,
  `docs/verification/P03_EXACT_REPRODUCTION.md`, and
  `docs/verification/P03_EMPIRICAL_REPRODUCTION.md`.
- Gate: `docs/architecture/P03_G2_OPERATOR_AND_HANOI_CONTRACT_PACKET.md` and
  accepted `docs/decisions/ADR-0002-original-nca-and-hanoi-interface.md`.

### Commands run and observed results

| Purpose | Command/tool | Result |
|---|---|---|
| Read paper | `pypdf` full 14-page extraction; Poppler render at 100 dpi; visual contact-sheet and detailed page review | Pass; equations, architecture, tables, figures, and algorithms inspected; PDF SHA-256 pinned |
| Audit upstream | `git log/status/remote`, full file inventory, notebook cell/metadata extraction, source inspection, archive listing, and SHA-256 scans | Pass; clean local clone at `8c85be1`; 13 source artifacts and 12 checkpoint files/manifests pinned; no license file found |
| Generate vectors | `python reference/original_nca/tools/generate_golden.py --upstream self-organized-control` | Pass; synthetic plus 3 shipped checkpoint cases generated |
| Unit regressions | `python -m unittest discover -s reference/original_nca/tests -v` | Pass; exact count recorded below |
| Verify upstream | `python reference/original_nca/tools/verify_upstream.py --upstream self-organized-control` | Pass; revision, 13 artifact hashes, and 3 fixed-checkpoint rollouts |
| Empirical attempt | `python reference/original_nca/tools/run_empirical.py --upstream self-organized-control --model model1 --episodes 3 --max-steps 100` | Pass; 15 conditions, seeds 0-2, right-censored at 100; distributions retained in empirical report |
| Repository smoke | bundled Python 3.12.14: `python scripts/run_smoke.py` | Pass; scaffold and updated reproducibility checks |
| Syntax/manifest checks | `compileall`, JSON parsing, scope scan, and governance hash validation | Pass |
| Optional lint probe | bundled Python `-m ruff check reference/original_nca scripts` | Not run: Ruff is not installed in the selected runtime; unit, compile, JSON, and diff checks passed |
| Close G2 documentation | PowerShell content assertions and P04-boundary scope scan | Pass; Option A recorded consistently and 0 P04 implementation files found |
| Revalidate after G2 | Bundled Python 3.12.14 by absolute path: `scripts/run_smoke.py` and `-m unittest discover -s reference/original_nca/tests -v`; `git diff --check` | Pass; scaffold/reproducibility smoke and all 12 original-NCA tests passed; clean diff formatting |
| Regenerate expanded golden vectors | Bundled Python 3.12.14: `reference/original_nca/tools/generate_golden.py --upstream self-organized-control --write reference/original_nca/golden/golden_vectors.json` | Pass; four operator cases regenerated and all three released checkpoints now include fixed-seed eight-action CartPole traces |
| Acceptance-audit unit regressions | Bundled Python 3.12.14: `-m unittest discover -s reference/original_nca/tests -v` | Pass; all 17 tests, including named mask/noise, damage, persistence, pool-reinitialization, checkpoint-CartPole-golden, and empirical-provenance tests |
| Acceptance-audit upstream verification | Bundled Python 3.12.14: `reference/original_nca/tools/verify_upstream.py --upstream self-organized-control` | Pass; pinned revision, 13 artifact hashes, and three checkpoint operator/CartPole rollouts |
| Independent backend comparison | Bundled Python 3.12.14: `reference/original_nca/tools/verify_tfjs.py --upstream self-organized-control --node <bundled-node>` | Pass; TensorFlow.js 3.7.0; local-delta max absolute error `4.31388617e-06`, full-step error `3.86685133e-06`, both below `2e-5` |
| Acceptance-audit empirical attempt | Bundled Python 3.12.14: `reference/original_nca/tools/run_empirical.py --upstream self-organized-control --model model1 --episodes 3 --max-steps 100 --output reference/original_nca/empirical_results.json` | Pass; 45 seeded episodes across 15 conditions; 14 condition summaries contain right-censored episodes; no statistical paper-equivalence pass claimed |
| Acceptance-audit repository validation | Bundled Python 3.12.14: `scripts/run_smoke.py`, `-m compileall -q reference/original_nca scripts`, reference JSON parse, and `git diff --check` | Pass; smoke, compilation, manifests, JSON, governance hashes, and diff formatting validated |
| Diagnose hosted CI | GitHub Actions run `35451832420`, Ubuntu 24.04, Python 3.12, NumPy 2.3.5 | Fail before repair: 3 of 17 tests rejected Windows-generated whole-array hashes; the remaining 14 tests passed. Observed hashes differed because optimized NumPy reductions are platform dependent. |
| Repair cross-platform golden checks | Generated `golden_arrays.npz`; reran bundled Python 3.12.14 unit suite, upstream verification, compile/JSON/archive checks, and `git diff --check` | Local pass: all 17 tests, three checkpoint operator/CartPole rollouts, and the 50,555-byte three-array archive. Exact hashes remain required on the declared Windows runtime; every platform now compares every stored element with `rtol=atol=2e-5`. Local repository smoke was not rerun to success because unrelated uncommitted user changes to the governed skill intentionally make its recorded package hash stale; those files were preserved and excluded from this repair. |
| Verify CI repair | GitHub Actions smoke run `35452266076` at commit `50f4a7e` | Pass on Ubuntu 24.04 in 14 seconds; repository smoke and all 17 original-NCA tests completed successfully |

### Quantitative measurements

- Executable topology: 32x32 cells, 6 channels, 3 convolution layers, and
  1,916 parameters. The paper states 1,854, a difference of 62.
- 8 input cells encode 4 observations with redundancy 2; 2 output cells encode
  actions; the schedule executes 10 possible counts (50-59).
- 3 released checkpoints contain 1,916 float32 values each (7,664 bytes).
- 13 authoritative artifacts plus 6 archived TensorFlow checkpoint members are
  content-hashed.
- 8 exact comparison boundaries are locked: local delta, full step, readout,
  fixed persistent-state rollout, fixed-checkpoint CartPole rollout, stochastic
  mask/noise, damage, and pool persistence/reinitialization.
- 17 deterministic Python regression tests pass.
- Empirical attempt: 3 seeds, 15 named conditions, 45 total episodes, 100-step
  censoring cap, and 14 condition summaries with at least one censored episode.
- 0 upstream source files or checkpoint bytes copied into tracked project files.
- 0 Hanoi adapter, environment, oracle, model, training run, or RTL files created.

### ADRs

- `ADR-0002` is **Accepted** at G2 on 2026-09-19.
- Accepted decision: immutable original contract plus disk-location one-hot
  encoding with `N_MAX=8`, 36 logical observations, six ordered unmasked
  directed actions, persistent between-move hidden state, and episode reset.

### Deviations from plan

- Exact historical TensorFlow execution and retraining were not claimed because
  the release does not pin TensorFlow/Gym/NumPy/CUDA versions or any historical
  seeds. The reference instead makes stochastic draws explicit and verifies the
  shipped graph/weights with a clean-room NumPy executor.
- The user-authorized implementation program edits changed two governance files;
  `governance/implementation-package.sha256` was updated to their current hashes.
- The upstream local clone was added by the user. It is preserved locally and
  ignored rather than nested into project Git because its license text is absent.

### Known limitations

- `setup.py` says MIT, but no license text or copyright notice is present;
  redistribution remains unresolved.
- The original resolved Python environment and all historical seeds are absent.
- Optimized NumPy reductions are not byte-identical between the Windows and
  Ubuntu wheels even at NumPy 2.3.5. Exact hashes therefore identify the
  declared Windows arithmetic runtime; cross-platform and cross-backend checks
  compare complete arrays at `rtol=atol=2e-5`.
- Current upstream code's 10,001-step maximum conflicts with the paper's
  13,273-step mean, so the paper table is not exactly regenerable from HEAD.
- The bounded CPU empirical run is right-censored and is an implementation smoke
  plus perturbation attempt, not a statistical replication of 100-run tables.
- Input coordinate `(5,12)` versus `(5,13)`, cross-episode grid reset, and the
  applied learning-rate schedule remain source/notebook ambiguities.

### G2 outcome and next-stage boundary

G2 is accepted and P03 is complete. P04 is now eligible to begin only upon an
explicit user request. P04, every Hanoi adapter, and all Hanoi-specific training
remain unstarted.

## P04 — Hanoi environment and oracle

### Status

- **Complete; accepted by the user** on 2026-09-19.
- Branch: `codex/p04-hanoi-environment`; implementation commit `ceb9a30`.
- Human gate: none. P05/G3 has not begun.

### Acceptance criteria

- [x] Read the complete P03 downstream contract and accepted ADR-0002 first.
- [x] Implement canonical states for `1 <= n <= 8`, all goals, exact 36-value observations, and the accepted six ordered unmasked actions.
- [x] Specify illegal actions as deterministic no-ops with a separate legality result.
- [x] Keep reward and target shaping outside transition semantics for G3.
- [x] Implement reproducible reset, terminal, caller-supplied move budget, serialization, and SHA-256 state/snapshot hashes.
- [x] Implement a reverse-graph optimal-distance and complete optimal-action-set oracle for training/evaluation only.
- [x] Independently check every oracle distance with a largest-disk recurrence.
- [x] Exhaust all states for disk counts 1--8, all goals, and all six actions, including legality, inverse edges, monotonicity, ties, and standard-start bounds.
- [x] Add and negatively test an oracle import/build firewall for model export and synthesized RTL artifacts.
- [x] Re-run repository smoke, P03 regressions, and reproducibility checks.
- [x] Update ledger and requirements traceability without beginning training.

### Artifacts

- `reference/hanoi/environment.py`, `__init__.py`, `environment_manifest.json`, and `README.md`
- `reference/hanoi/oracle.py`
- `reference/hanoi/tests/test_environment.py`
- `reference/hanoi/tests/test_oracle_exhaustive.py`
- `reference/hanoi/tests/test_firewall.py`
- `scripts/check_oracle_firewall.py`
- `docs/verification/P04_HANOI_ENVIRONMENT_AND_ORACLE.md`
- `.github/workflows/smoke.yml` and `scripts/run_smoke.py` integration

### Commands run and observed results

| Purpose | Command | Result |
|---|---|---|
| Initial bounded suite | bundled Python `-m unittest discover -s reference/hanoi/tests -v` | First run: 8/10 passed; exposed one incorrect hand-entered golden hash and a public-package docstring matching a forbidden import token |
| Corrected bounded suite | bundled Python `-m unittest discover -s reference/hanoi/tests -v` | Pass: 10/10 tests in 2.893 s; 29,520 states and 177,120 actions exhausted |
| P03 plus P04 regression | bundled Python `scripts/run_smoke.py`; bundled Python `-m unittest discover -s reference/original_nca/tests -v`; bundled Python `-m unittest discover -s reference/hanoi/tests -v` | Pass: smoke; 17/17 P03 tests in 0.130 s; 10/10 P04 tests in 2.936 s |
| Final hardened P04 suite/smoke | bundled Python `-m unittest discover -s reference/hanoi/tests -v`; bundled Python `scripts/run_smoke.py` | Pass: 11/11 tests in 6.185 s; smoke passed with 16 scaffold files, 20 directories, 7 governance hashes, NumPy 2.3.5 lock, Python 3.12, and clean oracle firewall |
| Static/manifest validation | `git diff --check`; bundled Python `-m json.tool reference/hanoi/environment_manifest.json` | Pass; no whitespace errors and valid JSON |
| Hosted CI | GitHub Actions smoke run `35453583846` for commit `7bc2e10` | Pass on Ubuntu in 16 s, including repository smoke, 17 P03 regressions, and the exhaustive P04 suite |

### Quantitative measurements

- 29,520 state/goal combinations checked: `3 * sum(3^n, n=1..8)`.
- 177,120 action attempts checked across all six ordered actions.
- 88,488 legal transitions and 88,632 illegal deterministic no-ops.
- 6,561 eight-disk assignments checked independently for each of three goals.
- 0 ambiguous optimal-action sets observed; the tuple-valued API and exhaustive reducing-action comparison preserve tie support.
- Every reverse-BFS distance matched the independent recurrence.
- Every standard source/distinct-goal distance matched `2^n-1` for `n=1..8`.
- 0 oracle tables or traces committed to deployable trees; 2 deliberate contaminated fixtures rejected by firewall tests.
- 0 training runs, Hanoi NCA adapters, model exports, or RTL behavior added.

### ADRs

- ADR-0002 remains accepted and unchanged. P04 implements its bounded interface.
- No new ADR was required. The actual move-budget value and all reward/target choices remain explicitly deferred to G3, as required.

### Deviations and limitations

- Exhaustive analysis found no ambiguous shortest-action sets for a fixed three-peg terminal tower. The oracle still returns a complete tuple, and the test computes the complete reducing set, so ties cannot be silently discarded if the contract changes.
- The move-budget mechanism is implemented, but no default policy value is selected because P05/G3 owns that decision.
- The firewall is a repository import/content/build-input guard, not a proof about untracked external build scripts. Later export and RTL stages must retain it in their artifact manifests.

### Next-stage boundary

P04 is complete. P05 may begin only on an explicit user request. P05 must read
the P03 downstream contract, accepted G2 evidence, original training contract,
and this P04 evidence, then stop at G3. No training has begun.

## P05 — Software controls, NCA training, and G3

### Status

- **At G3; awaiting human decision** on 2026-09-19.
- Branch: `codex/p05-hanoi-training-g3`; implementation commit `272a6b5` is
  pushed to the private `origin` repository.
- Human gate: **G3 not accepted**. ADR-0003 remains Proposed.
- P04 was explicitly accepted by the user before this stage began.
- P06 has not begun. The measured NCA checkpoint is finite but is **not
  recommended for functional freeze**.

### Acceptance criteria and disposition

- [x] Read both downstream contracts, ADR-0002, the original training contract,
  P04 executable evidence/tests, the stage ledger, and accepted ADRs first.
- [x] Preserve `reference/original_nca/` and use the P04 environment as the sole
  transition authority.
- [x] Implement and regression-test the locked 1,916-parameter local graph in a
  separate Hanoi adapter/model.
- [x] Define all 36 input and six output coordinates as configurable data; check
  collisions, distances, centering/bias, names, and action order.
- [x] Build the 29,520-case canonical hash-identity corpus, complete-set targets,
  leakage-safe partitions, and coverage manifest.
- [x] Measure budget, marker accumulation/clamp, schedule, score/target,
  terminal, reward, illegal-action, and feedback alternatives for G3.
- [x] Implement a conventional identical-contract control.
- [x] Separately measure operator/adapter regression, signal curriculum,
  supervised imitation, coherent persistent-grid DAgger, and independent-grid
  evaluation. RL was optional and was not run because reward remains deferred.
- [x] Record seeds, environment versions, curves, restarts, failures, hashes,
  pool behavior, legality, completion/truncation, margins, distance, n, goal,
  and reset-mode evidence.
- [x] Keep oracle/reward/target/distance out of adapter/model/runtime/export and
  rerun the firewall.
- [ ] Freeze a functional NCA model. The candidate is reproducible and finite,
  but weak generalization, 13/72 completion, and non-finite long-horizon DAgger
  make a functional freeze scientifically unjustified.
- [x] Prepare proposed ADR-0003 and the G3 decision packet; stop before P06.

### Artifacts

- `training/hanoi_nca/`: configurable layout, NumPy adapter, PyTorch model and
  runtime, canonical corpus, conventional control, staged experiment runner,
  difference manifest, and tests.
- `requirements/p05-training.lock`.
- `experiments/p05/`: exact dataset manifest, curves/results, per-episode
  records, finite failed-candidate NCA checkpoint, and conventional checkpoint.
- `docs/verification/P05_HANOI_LEARNABILITY.md`.
- `docs/architecture/P05_G3_TRAINING_AND_INTERFACE_PACKET.md`.
- Proposed `docs/decisions/ADR-0003-hanoi-training-and-runtime-boundary.md`.
- Expanded `scripts/check_oracle_firewall.py` and smoke workflow coverage.

### Commands run and observed results

| Purpose | Command | Result |
|---|---|---|
| P05 environment | bundled Python 3.12.14 virtual environment; `pip install torch==2.14.0+cpu --index-url https://download.pytorch.org/whl/cpu` | Pass; exact installed versions recorded in `requirements/p05-training.lock` |
| Initial P05 contract tests | `.venv-p05\\Scripts\\python.exe -m unittest discover -s training/hanoi_nca/tests -v` | Pass: 7/7 tests; later repeated after harness changes |
| Layout/corpus checks | P05 unit suite and experiment manifest generation | Pass: 36 inputs, 6 outputs, no collisions; 29,520 unique cases, 24 terminals, 29,496 singleton complete-set targets |
| Initial recorded restart | `run_experiment.py --seed 105 --control-epochs 30 --curriculum-iterations 30 --imitation-iterations 100 --dagger-iterations 30 --batch-size 4 --step-min 8 --step-max 12 --output-hidden-policy accumulate` | Completed in 109.467 s; negative result: control 14/72, coherent NCA 5/72, independent NCA 6/72; retained as measured failed restart in this ledger/report narrative |
| Clamp/schedule probes | seeds 106--112 with clamp-one, 8--12, 20--24, and 50--59 steps; 100--1,200 imitation iterations; fire rates 0.5 and 1.0 | Measured: clamp prevented marker growth; 50--59 and 20--24 improved minima but larger n degraded imitation; no probe was called a final result |
| First full candidate run | final command below before non-finite guard | Completed in 281.226 s; exposed non-finite persistent DAgger and a corrupted post-DAG checkpoint; artifact was replaced, failure retained and harness corrected |
| Final recorded G3 run | `.venv-p05\\Scripts\\python.exe training\\hanoi_nca\\run_experiment.py --output experiments\\p05 --seed 105 --control-epochs 300 --curriculum-iterations 100 --imitation-iterations 1200 --dagger-iterations 100 --batch-size 8 --step-min 20 --step-max 24 --output-hidden-policy clamp_one --supervised-fire-rate 1.0` | Completed in 361.579 s; DAgger detected 3 non-finite collection states and a non-finite first gradient, aborted, and rolled back; retained checkpoint finite |
| Syntax and P05 unit regression | `.venv-p05\\Scripts\\python.exe -m compileall -q training/hanoi_nca`; P05 unittest discovery | Pass; compilation and 7/7 tests |
| Oracle firewall | `.venv-p05\\Scripts\\python.exe scripts/check_oracle_firewall.py` | Pass before final documentation; repeated in final regression below |
| Final P03/P04/P05 and smoke regression | P03, P04, and P05 unittest discovery; `scripts/run_smoke.py`; firewall; `compileall`; JSON parse; `git diff --check` | Pass: 17/17 P03 in 0.134 s, 11/11 exhaustive P04 in 3.687 s, 8/8 P05 in 1.978 s; smoke passed with 8 governance hashes; firewall, compilation, 6 JSON files, and diff formatting passed |

### Quantitative measurements

- Layout: 0 collisions; Euclidean input/output mean 5.925232 and max
  12.041595; Chebyshev mean 5.268519 and max 9; centroid offset 0.687745;
  per-output mean-distance spread 0.665142.
- Dataset splits: train 2,648; seen-n validation 304; seen-n test 324;
  unseen n=7 validation 6,561; unseen n=8 test 19,683. Exact identity digests
  and full coverage strata are retained.
- Conventional control: loss 1.750808 to 0.054757; train accuracy 99.962%,
  seen-n validation 54.785%, seen-n test 60.559%, unseen n=7 31.976%, unseen
  n=8 32.342%; 33/72 closed-loop completions.
- NCA: curriculum minimum MSE 0.133098; imitation loss 1.785443 to 1.262405,
  minimum 0.539306. Open-loop seen-n test accuracy 23.602%; coherent and
  independent evaluation each completed 13/72 episodes.
- Persistent DAgger became non-finite at approximately 70 moves in three
  trajectories and its first gradient was non-finite. The harness aborted and
  rolled back; this is a model numerical failure, not a hardware result.
- Marker probe at 59 steps: raw output hidden channels 58.9266--59.0906 versus
  exactly 1.0 under clamp-one.
- `2**n-1` and `2*(2**n-1)` cover every corpus distance. Smaller tested budgets
  make states unsolvable by construction; exact counts are in `results.json`.
- Finite candidate SHA-256:
  `ffb1db3594e4257fa237975bf8da0134385f5f5b7f03bb65ecc87429ef87536b`.

### Deviations and limitations

- The selected 20--24 step candidate is deliberately shorter than the original
  50--59 schedule; both were probed, and G3 has not frozen a hardware epoch
  count.
- Supervised optimization used fire rate 1.0, while DAgger/evaluation used 0.5.
  This mismatch is explicit and contributes to the no-freeze disposition.
- No reward, legality feedback/mask, overflow penalty, state clamp, or RL was
  silently added. Long-horizon stabilization therefore remains unresolved.
- The current finite checkpoint demonstrates bounded learning only. It is not a
  robust Hanoi controller and not evidence of any Clef/autopoiesis claim.

### G3 boundary

Recommended Option A is to accept the measured interface/training choices while
requiring a bounded P05 stabilization continuation before any functional model
freeze or P06. Option B permits structural-only freeze with explicit
nonfunctional labeling; Option C revises one or more G3 choices. Until the user
chooses, ADR-0003 is Proposed, P05 remains at G3, and P06 is unauthorized.

### Hypothesis A locked-graph continuation — 2026-09-19

- Status: **complete as an experiment; acceptance failed; no model freeze**.
- Code checkpoint before execution: commit `28eca73`.
- Added exact peg-permutation transforms/tests, mixed 20--24 and 50--59
  schedules, consistent fire rate 0.5, standard-first coherent pools,
  arbitrary-state and on-policy phases, training-only legality/top-disk/
  peg-role/subgoal heads, independent probes, hard training-state rejection,
  a 510-decision soak, and phase/RNG/optimizer resume checkpoints.
- The initial `0.01` overflow-penalty attempt exceeded absolute state 4,000 and
  was interrupted; its standard-phase checkpoint is preserved under
  `experiments/p05_hypothesis_a_attempt1_unbounded_penalty/`.
- The corrected run completed in 134.502 s. It rejected 6 standard, 4
  arbitrary, and 5 DAgger over-limit states without accepting a non-finite
  update.
- Policy result: 2/20 short-schedule and 0/20 long-schedule diagnostic
  completions; 1,437 and 1,423 illegal attempts respectively.
- Held-out probes: legality 50.98%, top disk 33.33%, peg role 28.57%, subgoal
  disk 17.08%.
- The 510-decision inference soak remained finite but reached approximately
  `2.066e36`; numerical stability was not established.
- Final resumable checkpoint SHA-256:
  `0af769ffc93f4267d419e110268c4d4a7c164a4aaf29155b2fb112ace3d22afd`.
- Evidence: `docs/verification/P05_HYPOTHESIS_A.md`,
  `experiments/p05_hypothesis_a/results.json`, phase checkpoints, and the
  updated difference manifest.
- Final regression: 17/17 P03 tests in 0.210 s; 11/11 exhaustive P04 tests in
  6.131 s; 12/12 P05 tests in 2.316 s; repository smoke, oracle firewall,
  Python compilation, both changed JSON parses, and `git diff --check` passed.
- P05 remains at G3, ADR-0003 remains Proposed, and P06 remains unauthorized.
