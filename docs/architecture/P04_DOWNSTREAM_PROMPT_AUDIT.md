# P04 Downstream Prompt Audit

Date: 2026-09-19  
Scope: P05-P23 implementation prompts after completion of P04

## Outcome

The later prompts now route agents through P04's executable environment rather than relying on a generic description of Tower of Hanoi. The update preserves P03, ADR-0002, and every completed P04 decision. It does not select any G3 policy or begin P05.

## Evidence reviewed

- `reference/hanoi/environment_manifest.json`
- `reference/hanoi/environment.py`
- `reference/hanoi/oracle.py`
- `reference/hanoi/tests/test_environment.py`
- `reference/hanoi/tests/test_oracle_exhaustive.py`
- `reference/hanoi/tests/test_firewall.py`
- `scripts/check_oracle_firewall.py`
- `docs/verification/P04_HANOI_ENVIRONMENT_AND_ORACLE.md`
- P04 ledger and requirements-traceability entries

## Newly propagated facts

1. The executable environment, not a training wrapper or host reimplementation, is the transition authority.
2. Every illegal action is an exact no-op with `legal=false`, but every attempt consumes one budget unit.
3. Terminal completion takes precedence over truncation on the last permitted attempt, and a finished episode rejects further steps until reset.
4. P04 is reward-free. Rewards, penalties, target scaling, direct legality feedback, and the move-budget policy remain separate G3 decisions.
5. Canonical state/episode serialization and SHA-256 identities can align training, co-simulation, hardware logs, and Clef experiments.
6. Seeded reset uses a specified SHA-256 counter mapping. Dataset partitions must therefore use canonical state identities rather than assuming unique seeds.
7. Exhaustive evidence covers 29,520 state/goal combinations and 177,120 action attempts. Every nonterminal state currently has one shortest reducing action, but the tuple-valued oracle API remains the future-safe contract.
8. Oracle distances/actions are training/evaluation-only. The existing firewall must remain active through export, RTL, board, flow, and release stages.

## Prompt improvements

- P05 now requires canonical, leakage-auditable dataset manifests; explicit terminal-sample handling; distance-aware budget analysis; complete-set target plumbing; authoritative-environment trajectories; and separate diagnoses for policy failure, illegal-action exhaustion, and truncation.
- P06-P07 now bind models and fixed-point evidence to the P04 schema and snapshot identities while keeping the environment and oracle outside the model. Quantization must account for all `n/8` encodings.
- P09-P11 now state the precise accelerator boundary: observations/control in, scores/action out. Transition grammar, legality, budgeting, reset, and oracle knowledge remain host-side.
- P12 now verifies the full host loop, including no-op budget consumption, terminal/truncation priority, finished-episode rejection, strict encoding, and snapshot continuity.
- P13-P14 now require either direct use of the authoritative environment or a conformance-tested host implementation, with transaction and snapshot identities in hardware logs.
- P15-P17 now define comparable P04 episode sets, exact evaluation strata, offline-only optimality annotations, release provenance, and a passing release firewall.
- P18-P23 now separate an environment episode reset from organismal persistence, require explicit approval for every supervisor field crossing the Clef boundary, and keep snapshot hashes observational rather than organism inputs.

## Routing mechanism

`agent_setup/skill/clef-accelerator-builder/references/p04-downstream-contract.md` is mandatory reading for P05-P23. It is intentionally concise and points agents to executable authorities instead of duplicating their implementations.

## Preserved gates and limitations

- G3 still owns the move-budget value, reward/target policy, legality feedback, scaling, coordinate layout, recurrence, and output-marker decisions.
- P04's observed uniqueness of optimal actions is evidence about the accepted bounded graph, not permission to replace the tuple-valued oracle interface.
- The firewall is a repository/build-input guard, not proof about unknown external scripts; each later export and release stage must rerun it.
- Baseline NCA episode reset and later Clef organism persistence are deliberately different experimental protocols.
