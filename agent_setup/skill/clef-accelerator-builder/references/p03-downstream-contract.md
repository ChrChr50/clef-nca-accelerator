# P03 Downstream Contract

Read this reference for P04-P23. It summarizes routing and non-obvious consequences of the accepted P03 evidence; the machine-readable and accepted repository artifacts remain authoritative.

## Authority and required read order

1. `docs/decisions/ADR-0002-original-nca-and-hanoi-interface.md` - accepted G2 decision.
2. `reference/original_nca/operator_manifest.json` - executable operator and schedule contract.
3. `reference/original_nca/DISCREPANCIES.md` - paper/source/demo differences that later work must not silently resolve differently.
4. `reference/original_nca/provenance.json` and `PROVENANCE.md` - pinned revision, hashes, and redistribution boundary.
5. `docs/verification/P03_EXACT_REPRODUCTION.md` - exact comparison boundaries.
6. `reference/original_nca/golden/golden_vectors.json` and tests - regression authority.
7. `docs/verification/P03_EMPIRICAL_REPRODUCTION.md` - bounded empirical evidence and unavailable historical facts.
8. `docs/architecture/P03_G2_OPERATOR_AND_HANOI_CONTRACT_PACKET.md` - accepted rationale and alternatives.

Do not copy upstream source or checkpoint bytes into tracked artifacts while its incomplete license record remains unresolved. Access the ignored pinned clone and verify its revision/hashes through the existing tools.

## Locked original operator facts

- State is float32 NHWC `[B,32,32,6]`; random initialization is uniform `[-0.1,0.1)`.
- Local delta is learned cross-correlation `3x3x6 -> 20`, ReLU, pointwise `20 -> 30`, ReLU, pointwise `30 -> 6`, linear. All layers have biases.
- Exact parameter count is 1,916: 1,100 + 630 + 186. The paper's 1,854 is not the executable count.
- Per-cell arithmetic is 1,860 MACs plus 56 bias additions before activation/quantization: `20*54 + 30*20 + 6*30`.
- First-layer padding is zero SAME. The learned perception is neither Sobel nor depthwise.
- There is no inference clipping and no living mask in the accepted controller configuration. The `[-5,5]` bound is a training-only overflow penalty.
- One Bernoulli bit per cell is shared by all six channels; the Python predicate is `uniform <= 0.5`. Optional update noise is added to delta before masking.
- Full-step order is: compute delta from the old state; add masked residual; clear channels 2 and 3 globally; fully clear active input cells; add marker template; add scaled observation to input channel 0.
- Input cells therefore hard-clamp all six channels every NCA step. Output channel 3 is rewritten, but output channels 4 and 5 accumulate `+1` per NCA step in the raw executable behavior.
- Readout is channel 0 at output-cell coordinates; ties choose the lowest action index. Original DQN values divide raw outputs by `0.01`.
- A declared `(50,60)` recurrent schedule executes 50-59 steps. Grid state persists between environment moves.
- Exact historical stochastic training and paper tables are not reproducible from the release. Do not invent historical dependency versions, seeds, episode-reset behavior, or an uncensored equivalence claim.

## Accepted Hanoi derivative contract

- `N_MAX=8`.
- Observation order is fixed as four values per disk from smallest to largest: three one-hot peg values plus one present bit; then three one-hot goal values; then one normalized active-disk-count value. Total: 36 logical observations.
- Smaller puzzles keep the same vector length; absent disks use peg values zero and present=0.
- Six ordered, unmasked actions are `0->1`, `0->2`, `1->0`, `1->2`, `2->0`, `2->1`.
- The host enforces legal transition grammar. Primary action selection remains raw deterministic argmax. Legality masking is permitted only as a labeled fallback/ablation.
- Hidden grid state persists between moves and resets at accepted baseline episode boundaries.
- The local `30 -> 6` layer still emits six state-channel deltas at every cell. Six Hanoi actions mean six output cells, not a larger neural output layer.
- Exact input/output coordinates, redundancy, normalization, output-marker accumulation policy, reward/target scale, and the policy-training schedule remain P05/G3 decisions. Every choice is recorded in the difference manifest.

## Consequences for implementation

- P04 can exhaustively validate the complete accepted bounded state space: `3^8 = 6,561` disk-location states for each goal, plus all smaller `n` projections. Use reverse-graph shortest-distance tables or an independently checked equivalent oracle.
- P05 must keep `reference/original_nca/` immutable. It should share unchanged operators through tests, not by weakening provenance boundaries. It must explicitly compare original-style grid/environment pool sampling with episode-coherent persistent pairing for Hanoi.
- P05/G3 must decide whether to preserve raw output hidden-channel accumulation or declare a clamp/marker change. This affects long-horizon numerical range and RTL commit logic.
- P06 manifests must specify coordinates, observation normalization, six-action order, recurrent-step selection, I/O rewrite order, reset, marker behavior, and all random-stream boundaries.
- P07 must profile channels separately, especially output channels 4/5, across 50-59 internal steps and complete multi-move episodes. Accumulator fan-ins are exactly 54, 20, and 30.
- P09 implements the local delta only. I/O rewriting, mask semantics, and environment action selection are outside the neural layer engine.
- P11 mask-zero cells still undergo global channel-2/3 clearing and any input/output rewrite. A blind old-state copy is incorrect at I/O cells and for identifier channels.
- P12 retains exact tests for post-update input hard-clamp, globally cleared identifier channels, output hidden-channel accumulation, zero padding, shared mask, damage/noise order, 50-59 schedule, persistence, and lowest-index argmax ties.
- P13-P14 target the accepted provisional DE1-SoC and must read `docs/architecture/DE1_SOC_PROVISIONAL_PLATFORM_AND_BRINGUP.md`, verify the actual board revision, and keep Quartus/Cyclone-V integration outside the portable core.

## Upstream capabilities relevant to Clef controls

The upstream repository already contains mechanisms beyond the accepted CartPole configuration: per-cell fire rate/energy, energy-scaled updates, living masks, connectivity enforcement, custom channels, damage, moved/hidden I/O, environment exploration, gradient following, and randomized-I/O Boolean tasks. Before P18 invents a new mechanism, audit:

- `self-organized-control/code/SelfOrgControl/NeuralCA.py`
- `self-organized-control/code/AdditionalExperiments/ExploreEnvironment/`
- `self-organized-control/code/AdditionalExperiments/FollowGradient/`
- `self-organized-control/code/AdditionalExperiments/ComputeNOTXOR/`
- the paper's Discussion and Additional Experiments sections.

These are conventional NCA mechanisms and useful matched controls. They do not establish endogenous function, organismal membership, reciprocal maintenance, CEC, or Medium Rosen. P18 must distinguish reuse as a control from the new Clef mechanism under test.
