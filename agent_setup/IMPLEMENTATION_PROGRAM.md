# Clef/NCA Accelerator Agent-Assisted Implementation Program

## Purpose

This program turns the project into a sequence of reviewable implementation stages. The first release is a conventional fixed-weight NCA accelerator for bounded Tower of Hanoi. It is the controlled engineering ancestor of Clef, not an approximate claim of autopoiesis. The second release replaces the fixed effective organization with a spatial, resource-limited, locally plastic and structurally reconfigurable substrate, then tests whether a runtime organization achieves closure to efficient cause.

Use one persistent implementation task. Give it the bootstrap prompt once, then provide one stage prompt at a time from `STAGE_PROMPTS.md`. Do not give all stages at once. Repository artifacts, tests, ADRs, and the stage ledger—not chat memory—are the authoritative implementation state.

## Number of prompts

Use 24 stage prompts, numbered P00 through P23:

1. P00 — Bootstrap the implementation task and load governing context.
2. P01 — Research and select repository, FPGA, HDL, verification, and ASIC toolchains.
3. P02 — Create the GitHub repository and reproducible project scaffold.
4. P03 — Reproduce the original paper’s NCA in Python, validate its reported behavior, and lock its executable operator graph.
5. P04 — Implement and exhaustively test the Hanoi environment and oracle.
6. P05 — Establish software controls and train the floating-point Hanoi NCA.
7. P06 — Freeze the model and generate the complete machine-readable specification.
8. P07 — Profile, quantize, and build the bit-accurate fixed-point golden model.
9. P08 — Implement fixed-point RTL primitives and infrastructure.
10. P09 — Implement and verify the folded local-rule engine.
11. P10 — Implement state memory and neighborhood generation.
12. P11 — Implement cellular epochs, masks, commit logic, readout, and the host-neutral core.
13. P12 — Build exact co-simulation and full regression coverage.
14. P13 — Add the selected FPGA platform wrapper and software driver.
15. P14 — Bring up the FPGA and demonstrate closed-loop Hanoi operation.
16. P15 — Run PPA and numerical design-space optimization.
17. P16 — Harden the core for ASIC portability and synthesize it to a selected technology.
18. P17 — Complete physical design or the strongest available tapeout-ready release.
19. P18 — Freeze the NCA baseline and specify the Clef transition and matched controls.
20. P19 — Implement the spatial Clef tile/patch substrate.
21. P20 — Implement local resource, eligibility, and plasticity dynamics.
22. P21 — Implement dynamic effective topology, decay, recruitment, and persistence.
23. P22 — Couple Clef continuously to Hanoi and run causal-closure interventions.
24. P23 — Optimize, physically implement, and release the Clef candidate with bounded claims.

## Human decision gates

The implementation agent should proceed autonomously within a stage, but stop at these gates with a concise decision packet and an ADR draft:

| Gate | Decision | Must contain |
|---|---|---|
| G1 | Repository visibility, license, budget, FPGA family/board, acceptable proprietary tools | Current evidence, cost/availability, I/O, LUT/DSP/BRAM headroom, partial-reconfiguration relevance, ASIC portability consequences |
| G2 | Executable NCA operator graph and Hanoi observation/action contract | Exact tensor shapes, channel semantics, padding, activation, stochastic update semantics, reset/clamp behavior, bounded `N_MAX` |
| G3 | Training success contract | Dataset/task distribution, imitation/RL ladder, legality treatment, minimum success threshold, generalization tests |
| G4 | Fixed-point contract | State/weight/accumulator formats, rounding, saturation, per-layer scaling, accepted behavioral loss |
| G5 | Baseline microarchitecture | MAC-lane parameter, state-memory organization, neighborhood loader, initial clock target, host protocol |
| G6 | FPGA signoff configuration | Final board image, timing target, debug access, hardware demonstration protocol |
| G7 | ASIC target | PDK/library, SRAM strategy, clock/voltage corners, actual shuttle versus tapeout-ready GDS scope |
| G8 | Clef physical realization | One tile per physical engine versus patch folding, mesh size, synchrony/event protocol, what fixed meta-rules count as substrate |
| G9 | Clef viability and closure experiment | Resource boundary conditions, decay rates, forbidden external credit paths, candidate closure capacities, preregistered intervention criteria |

The agent may make reversible defaults before a gate, but must not silently commit the repository to one of these forks.

## Completion contract for every stage

Each stage must end with:

1. Implemented artifacts, not only a plan.
2. Tests proportionate to the change and their exact commands/results.
3. Updated `docs/status/STAGE_LEDGER.md`.
4. Updated requirements-to-evidence traceability.
5. An ADR for every architectural choice made.
6. A clean summary of files changed and known limitations.
7. The next prompt readiness state or a single explicit human gate.
8. No unsupported novelty, performance, CEC, or computability claim.

## Recommended repository layout

```text
.
├── AGENTS.md
├── README.md
├── LICENSE
├── pyproject.toml
├── Makefile
├── docs/
│   ├── architecture/
│   ├── decisions/
│   ├── requirements/
│   ├── status/STAGE_LEDGER.md
│   └── verification/
├── reference/
│   ├── hanoi/
│   ├── nca_float/
│   └── nca_fixed/
├── training/
├── model_export/
├── models/
├── rtl/
│   ├── common/
│   ├── nca_core/
│   ├── clef/
│   └── generated/
├── tb/
│   ├── unit/
│   ├── cosim/
│   └── formal/
├── sw/
├── boards/
├── flows/
│   ├── fpga/
│   └── asic/
├── experiments/
├── scripts/
└── third_party/
```

Keep the technology-independent core free of vendor primitives. Put FPGA RAMs, PLLs, bus wrappers, and debug cores behind wrappers under `boards/` or `flows/fpga/`. Put ASIC SRAM wrappers and library constraints under `flows/asic/`.

## Git and GitHub workflow

- Create a protected baseline branch only after P17 signoff.
- Use `codex/pNN-short-name` branches for stages.
- Prefer one reviewable pull request per stage or per coherent substage.
- Tag the NCA baseline release before P18, for example `nca-baseline-v1.0.0`.
- Develop Clef from the tagged interface contract without rewriting baseline history.
- Never commit credentials, proprietary PDK contents, vendor license files, or generated multi-gigabyte build directories.

## Why this structure accommodates Clef

The baseline remains conventional, but its interfaces anticipate later replacement:

- local-rule engine behind a strict request/result contract;
- memory and neighborhood generation separated from arithmetic;
- cell metadata separated from dynamic state;
- scheduler separated from tile transition semantics;
- environment transducers separated from internal policy;
- deterministic tracing, snapshots, and damage injection present from the beginning;
- vendor-specific resources isolated behind wrappers;
- parameterized numerical formats, grid dimensions, and parallelism;
- no Hanoi algorithm or semantic coalition labels in RTL.

These hooks make Clef possible without pretending the NCA already possesses closure.
