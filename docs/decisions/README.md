# Architecture Decision Records

Architecture Decision Records (ADRs) preserve choices that constrain later architecture, portability, numerical behavior, verification, or scientific interpretation.

## Lifecycle

1. Copy `ADR-TEMPLATE.md` to `ADR-NNNN-short-title.md` using the next four-digit number.
2. Use `Proposed` while evidence is being gathered.
3. Human-gate ADRs must remain `Proposed` and must identify their gate until the user explicitly chooses an option.
4. Change the status to `Accepted` only after the authorized decision. Record the decision date and evidence.
5. Use `Superseded by ADR-NNNN` rather than rewriting an accepted decision. Use `Rejected` for considered choices that were explicitly declined.
6. Link the ADR from the relevant stage ledger entry and requirements rows.

Do not use an ADR to turn a speculative mechanism or scientific claim into an established result. Evidence and claim level remain separate.

## Index

| ADR | Title | Status | Gate | Stage |
|---|---|---|---|---|
| ADR-0001 | Primary platform, toolchain, and repository policy | Accepted | G1 | P01 |
| ADR-0002 | Immutable original NCA and bounded Hanoi interface | Accepted | G2 | P03 |
| ADR-0003 | Hanoi training and runtime boundary | Proposed | G3 | P05 |
