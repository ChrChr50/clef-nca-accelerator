# Stage Contract

## At stage start

1. Read the current stage prompt and ledger.
2. Inspect existing code, tests, reports, ADRs, and uncommitted changes.
3. Restate the stage’s acceptance criteria in the ledger if absent.
4. Identify whether the stage contains a declared human gate.
5. Continue without asking questions when a reversible, evidence-preserving default suffices.

## During implementation

- Keep changes within the stage boundary.
- Preserve user changes and unrelated work.
- Prefer generated machine-readable manifests over duplicated constants.
- Record tool versions and exact commands.
- Add meaningful tests at the lowest useful layer before integration tests.
- Keep long generated outputs out of Git; retain concise reports, checksums, manifests, and reproduction commands.
- Use ADRs for decisions that constrain later architecture, portability, numerical behavior, or scientific interpretation.

## Human gate packet

When a gate is reached, provide:

1. The exact decision.
2. Two or three viable options.
3. Measured or sourced evidence.
4. Effect on baseline schedule and risk.
5. Effect on later Clef architecture.
6. Effect on FPGA and ASIC portability.
7. A recommendation.
8. A draft ADR that remains unaccepted.

Do not implement the irreversible branch until the user chooses.

## At stage end

Update `docs/status/STAGE_LEDGER.md` with:

- status;
- commit or branch;
- artifacts;
- commands run;
- pass/fail results;
- quantitative measurements;
- ADRs added or accepted;
- deviations from plan;
- known limitations;
- next-stage prerequisites.

Also update requirements-to-evidence traceability. Report only tests actually run and results actually observed.
