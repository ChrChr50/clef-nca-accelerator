# Project Instructions

Use `agent_setup/skill/clef-accelerator-builder/SKILL.md` for all architecture, model, RTL, verification, FPGA, ASIC, and Clef experimental work in this repository. Read it completely before stage work, together with its referenced invariants and stage contract.

The authoritative implementation state is `docs/status/STAGE_LEDGER.md`. Work only on the stage explicitly requested by the user. Read the applicable stage prompt, ADRs, and requirements before changing interfaces.

The fixed-weight Tower-of-Hanoi NCA is the guaranteed baseline deliverable. It is a controlled ancestor of Clef and must not be described as autopoietic or closed to efficient cause. Full Clef is a later spatial, locally plastic, resource-limited, structurally reconfigurable architecture whose closure claims require intervention evidence.

Keep the synthesizable SystemVerilog core portable. Isolate FPGA vendor primitives, board buses, memories, PLLs, debug IP, ASIC SRAMs, PDK data, and technology cells behind wrappers. Never commit credentials, vendor license files, proprietary PDK data, or generated build trees.

For every stage, implement artifacts, run proportionate tests, update the ledger and traceability, record architectural choices in ADRs, and report only measurements actually obtained. Stop at declared human gates with options, evidence, consequences, a recommendation, and an unaccepted ADR draft.

The implementation package under `agent_setup/` is tracked and integrity-checked. Do not silently edit it; update `governance/implementation-package.sha256` and explain the governance change in the stage ledger if an authorized change is required.
