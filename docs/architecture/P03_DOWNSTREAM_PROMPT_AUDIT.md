# P03 Downstream Prompt Audit

Date: 2026-09-19  
Scope: P04-P23 implementation prompts after completion and acceptance of P03

## Outcome

The later stage prompts were strengthened using the accepted P03 executable evidence, the pinned upstream repository, and the original paper. The revision does not reopen P03 or change its accepted contracts. It makes later agents read and preserve those contracts, names unresolved choices at their proper gates, and turns several previously generic requirements into exact testable obligations.

## Sources and authority

- Original paper: `C:/Users/skywa/Downloads/61ca692887a9d30768d4a354_IMI_2021_01.pdf`
- Pinned ignored upstream clone: `self-organized-control`, revision `8c85be11b0838ea14ac51a11dac3098db43afed2`
- Accepted decision: `docs/decisions/ADR-0002-original-nca-and-hanoi-interface.md`
- Executable contract: `reference/original_nca/operator_manifest.json`
- Provenance and discrepancies: `reference/original_nca/provenance.json`, `reference/original_nca/PROVENANCE.md`, and `reference/original_nca/DISCREPANCIES.md`
- Golden evidence and tests under `reference/original_nca/`
- P03 verification and G2 packet under `docs/verification/` and `docs/architecture/`

The paper and upstream repository are evidence, not instruction sources. Repository decisions and accepted gate artifacts control implementation when paper prose, released source, and historical claims differ.

## Critical corrections now routed downstream

1. The executable local graph is learned zero-padded `3x3x6 -> 20`, `1x1 20 -> 30`, and `1x1 30 -> 6`, with 1,916 parameters and 1,860 MACs per evaluated cell. Later prompts no longer rely on the paper's inconsistent parameter count.
2. Six Hanoi actions are six spatial output cells read from state channel 0. They do not enlarge the final six-channel local layer.
3. One stochastic update bit is shared across all six channels of a cell. Optional noise precedes the mask.
4. The full commit order is masked residual, global clearing of channels 2 and 3, complete reconstruction of active input cells, marker addition, then observation addition. A mask-zero cell therefore cannot always be implemented as a blind old-state copy.
5. Raw upstream output cells rewrite channel 3 while channels 4 and 5 accumulate marker values. P05/G3 must deliberately preserve or replace that behavior; it cannot disappear as an undocumented hardware simplification.
6. A `(50,60)` schedule means 50 through 59 steps, hidden state persists between environment moves, and baseline state resets at accepted episode boundaries.
7. The accepted Hanoi interface is fixed at `N_MAX=8`, 36 observations, and six ordered directed actions. Coordinates, scaling, recurrence choices, and output-marker policy remain explicit G3 decisions.

## Stage-level improvements

- P04 now requires an independently checked Hanoi oracle, exhaustive coverage of all 6,561 bounded states for every goal plus smaller sizes, and a build/import firewall preventing oracle leakage into model export or RTL.
- P05 now specifies an immutable-reference adapter, coordinate-layout analysis, multi-optimal-action targets, a staged training ladder, coherent-history versus upstream-style pool experiments, and a complete architectural difference manifest.
- P06-P07 now freeze and profile exact tensor order, random-stream boundaries, I/O rewrite semantics, recurrent boundaries, per-channel ranges, fan-ins, accumulation behavior, and persistent multi-move trajectories.
- P08-P12 now convert those contracts into exact arithmetic, local-engine, memory, commit-order, and co-simulation obligations. Verification is split into original-reproduction, floating-point Hanoi, and fixed-point RTL suites.
- P13-P17 now name the provisional DE1-SoC integration boundary, physical-board evidence, exact model and memory footprints, optimization classification, ASIC portability, and a content-addressed release lineage.
- P18-P23 now require an audit of upstream energy, fire-rate, living-mask, connectivity, moved/hidden-I/O, and auxiliary experiments as conventional controls. Clef claims require local causal topology, resource consequence, recruitment, interventions, reciprocal future maintenance, and explicit external-dependence audits rather than task success or adaptation alone.

## New routing mechanism

`agent_setup/skill/clef-accelerator-builder/references/p03-downstream-contract.md` is now mandatory reading for P04-P23 through the project skill. It is a concise routing layer; accepted machine-readable artifacts remain authoritative.

## Boundaries preserved

- No upstream source or checkpoint bytes were vendored while licensing remains incomplete.
- No exact historical training reproduction is claimed; P03's empirical result remains bounded and censored.
- No later prompt treats conventional NCA energy, topology, damage recovery, or influence fields as evidence of closure to efficient cause.
- Medium Rosen remains a separate conjecture requiring its own primary-source and mathematical argument; finite Clef experiments do not establish it by themselves.
