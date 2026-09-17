# Clef/NCA Accelerator

Private development repository for the fixed-weight Tower-of-Hanoi neural cellular automata (NCA) accelerator and its later, separately gated Clef research extensions.

The provisional FPGA platform is the school-provided Terasic DE1-SoC. The technology-independent core will be synthesizable SystemVerilog shared by the Quartus/Cyclone V FPGA lane and the Yosys/OpenROAD ASIC-exploration lane. Vendor and technology dependencies are confined to wrappers.

## Repository authority

- `AGENTS.md` defines repository working rules.
- `agent_setup/` contains the complete implementation program, stage prompts, project skill, invariants, and stage contract.
- `docs/status/STAGE_LEDGER.md` is the authoritative stage state.
- `docs/requirements/REQUIREMENTS_TRACEABILITY.md` maps requirements to evidence.
- `docs/decisions/` contains architectural decision records.

Only the stage explicitly requested by the user may be executed. P02 establishes this scaffold; it contains no NCA model or RTL behavior.

## Source layout

- `reference/` — executable floating-point and fixed-point specifications.
- `training/` — training and evaluation configuration.
- `model_export/` — frozen model manifests, tensors, checksums, and validators.
- `rtl/` — portable core and technology-wrapper interfaces.
- `tb/` — HDL tests, co-simulation, formal harnesses, and fixtures.
- `sw/` — host environment, drivers, and control software.
- `boards/` — board-specific integration, including the provisional DE1-SoC.
- `flows/` — reproducible FPGA and ASIC build flows.
- `experiments/` — experiment specifications and concise result manifests.
- `docs/` — architecture, decisions, requirements, status, and evidence policy.

Repository-level smoke scripts remain under `scripts/`; `tests/` is reserved for non-HDL project tests. Generated outputs belong under ignored `artifacts/` paths.

## P02 smoke check

From the repository root with Python 3.12:

```text
python scripts/run_smoke.py
```

The check uses only the Python standard library. Its zero-dependency environment is recorded in `requirements/ci.lock`.

## Rights

This repository is private and all rights are reserved. See `LICENSE`. No public release or open-source grant has been authorized.
