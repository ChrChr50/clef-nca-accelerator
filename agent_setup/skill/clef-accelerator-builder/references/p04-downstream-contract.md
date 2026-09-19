# P04 Downstream Contract

Read this reference for P05-P23. It summarizes the accepted P04 executable evidence and its non-obvious consequences. The files listed under authority remain controlling.

## Authority and required read order

1. `reference/hanoi/environment_manifest.json` - machine-readable environment contract.
2. `reference/hanoi/environment.py` - executable state, observation, transition, reset, episode, serialization, and hash semantics.
3. `docs/verification/P04_HANOI_ENVIRONMENT_AND_ORACLE.md` - exhaustive evidence, limitations, and deferred boundary.
4. `reference/hanoi/tests/test_environment.py` and `test_oracle_exhaustive.py` - conformance and exhaustive regression authority.
5. `scripts/check_oracle_firewall.py` and `reference/hanoi/tests/test_firewall.py` - deployable-artifact boundary.
6. `reference/hanoi/oracle.py` - training/evaluation-only labels and distances. Read it only when the stage is authorized to train or evaluate; never import or translate it into deployment artifacts.
7. `docs/decisions/ADR-0002-original-nca-and-hanoi-interface.md` - accepted interface decision that P04 implements.

The environment owns transition truth. Later software, host drivers, RTL tests, and Clef experiments must call it or prove conformance to it rather than create an informal second Hanoi grammar.

## Locked executable environment facts

- A state is `HanoiState(locations, goal_peg)`, where locations are peg indices in smallest-to-largest disk order. Disk ordering is implicit, so all `3^n` location assignments are canonical legal states for `1 <= n <= 8`.
- `encode_observation` produces exactly 36 floats: eight `[peg0, peg1, peg2, present]` slots, three goal bits, then `n/8`. `decode_observation` is strict and rejects noncanonical encodings.
- Actions are unmasked and ordered `0->1`, `0->2`, `1->0`, `1->2`, `2->0`, `2->1`.
- `transition` returns an exact state no-op, `legal=false`, and no moved disk for an illegal action.
- Every attempted action, legal or illegal, increments `moves_taken`. Completion on the final allowed attempt is terminal rather than truncated. Calling `step` after terminal or truncation raises `EpisodeFinishedError` until reset.
- P04 defines no reward, penalty, target scaling, legality feedback to the policy, or default move-budget value. Those remain G3 decisions and must not be confused with transition semantics.
- Seeded reset is the runtime-independent SHA-256 counter mapping `clef.hanoi.reset.v1:<seed>:<disk>` modulo three. Standard-source and explicit-location reset are also authoritative modes.
- State and episode serialization use strict, sorted, compact UTF-8 JSON. SHA-256 state and snapshot hashes are conformance identities. The snapshot schema is `clef.hanoi.snapshot.v1`.

## Oracle evidence and boundary

- Reverse BFS and a structurally independent largest-disk recurrence agree on all 29,520 state/goal combinations for `n=1..8`.
- Exhaustive checking covers 177,120 action attempts: 88,488 legal transitions and 88,632 illegal no-ops.
- Every standard source-to-distinct-goal distance is `2^n-1`; the maximum eight-disk distance is 255.
- No ambiguous shortest-action set exists in the accepted bounded three-peg terminal-goal graph. `optimal_actions` nevertheless returns a tuple, and downstream code must consume the tuple-valued contract so a future superseding environment cannot silently lose ties.
- The oracle is authorized only for training labels, evaluation metrics, and tests. It is forbidden from `model_export/`, `rtl/`, `boards/`, `flows/`, public environment exports, generated memories, host deployment packages, and runtime policy inputs.
- Never export distance tables, optimal actions, oracle traces, recursive rules, or derived solution ROMs. Run `scripts/check_oracle_firewall.py` after changes to any deployable tree and retain it in CI/release manifests.

## Consequences for P05-G3

- Use the P04 environment directly for trajectories and evaluation. Keep targets/rewards in training-only modules.
- Define data partitions by canonical state identity or state hash, not merely by reset seed, because different seeds can map to the same state. Report coverage by disk count, goal, distance, and reset mode.
- The full bounded supervised corpus contains 29,520 state/goal cases including terminals. Terminal cases have no optimal action and require an explicit training treatment.
- Although the accepted graph currently has one optimal action per nonterminal state, retain complete-set target plumbing and report the measured uniqueness instead of hard-coding a scalar-only oracle interface.
- G3 must choose a positive move-budget policy. Evaluate it against the exact initial-state distance distribution and distinguish failure, illegal-attempt exhaustion, and budget truncation. A budget smaller than the initial oracle distance makes some episodes unsolvable by construction.
- G3 must separately decide illegal-action training treatment, reward or absence of reward, target scaling, whether legality is exposed as feedback, and evaluation metrics. None may change the P04 no-op transition.

## Consequences for deployment and Clef

- The accelerator boundary is observation in and six scores/action out. The host owns P04 transitions, budgeting, termination, truncation, and reset; the accelerator contains no Hanoi grammar or oracle.
- If host code cannot call the Python environment, generate non-oracle conformance vectors from `environment.py` and prove the alternate implementation matches actions, observations, terminal/truncation priority, snapshots, and hashes.
- Baseline NCA state resets at the accepted episode boundary. In later continuous Clef experiments, the P04 environment starts a new episode while the organismal mesh persists. This is a deliberate experimental difference and must be named, not implemented as an accidental reset omission.
- P04 exposes legality and episode status to the experimental supervisor, but that does not authorize feeding them to the policy or mesh. G3/G9 must specify the actual sensor and resource boundary. Oracle distance and optimal action are never runtime signals.
