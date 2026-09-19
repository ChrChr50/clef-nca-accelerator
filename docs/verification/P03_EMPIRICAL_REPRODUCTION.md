# P03 empirical CartPole reproduction report

## Status

Empirical reproduction was attempted with the released model 1 checkpoint,
clean-room CartPole dynamics, explicit recorded seeds, the released 50-through-59
NCA-step schedule, persistent grid state, and the raw Python I/O semantics.
These are new measurements, not the paper's historical runs.

## Paper targets

The paper reports 100-run mean +/- standard deviation scores of:

| Update noise | No damage | Damage after input | Uniformly distributed damage |
|---|---:|---:|---:|
| Off | 13,273 +/- 11,905 | 2,598.19 +/- 2,241 | 391.6 +/- 283 |
| On | 1,296.3 +/- 899 | 739.7 +/- 473 | 345.7 +/- 214 |

It also reports eight individual input-deletion experiments over 25 runs with
noise and damage, and deletion of both cart-position cells at 3,926.7 +/- 2,383
over 25 runs without noise or damage.

## Released-artifact blockers

The exact historical experiment cannot be reconstructed from the release:

- no training or evaluation seeds are recorded;
- TensorFlow, Gym, NumPy, CUDA, cuDNN, and GPU versions are unpinned;
- the released environment terminates after step 10,000, making the reported
  13,273-step mean impossible under current HEAD;
- the released test loop does not explicitly reset its one-element NCA pool
  between episodes, while the paper says a random grid initializes each
  simulation;
- the paper does not identify unambiguously which shipped model generated each
  table, and the notebook defaults to model 2 while the demo labels three models;
- the exact conversion relationship between archived TensorFlow checkpoints and
  browser checkpoints is not recorded;
- the per-step probability used for "one uniform damage every four input
  updates" is not stated; this attempt uses `1/(4*55) = 1/220`.

## Bounded attempt

To keep this stage reproducible on a CPU-only development machine, the recorded
attempt used model 1, seeds 0-2, and a 100-environment-step censoring cap. It
covered baseline, update noise, damage after input with probability 0.5,
uniform damage with per-NCA-step probability 1/220, both damage modes combined
with update noise, all eight single-input deletions under noise and damage, and
deletion of both cart-position inputs without noise/damage.

The exact command was:

```text
python reference/original_nca/tools/run_empirical.py --upstream self-organized-control --model model1 --episodes 3 --max-steps 100
```

Scores at 100 are right-censored and must not be compared as uncensored paper
scores. Observed episode lengths (mean +/- sample standard deviation, with
minimum and maximum) were:

| Condition | N | Steps |
|---|---:|---:|
| Baseline | 3 | 100.0 +/- 0.0 (100-100) |
| Noisy update | 3 | 100.0 +/- 0.0 (100-100) |
| Damage after input | 3 | 100.0 +/- 0.0 (100-100) |
| Noisy + damage after input | 3 | 58.33 +/- 39.27 (22-100) |
| Uniform damage | 3 | 100.0 +/- 0.0 (100-100) |
| Noisy + uniform damage | 3 | 100.0 +/- 0.0 (100-100) |
| Delete both cart-position cells, no noise/damage | 3 | 100.0 +/- 0.0 (100-100) |
| Delete input 0, noise + damage | 3 | 37.33 +/- 15.50 (22-53) |
| Delete input 1, noise + damage | 3 | 58.33 +/- 39.27 (22-100) |
| Delete input 2, noise + damage | 3 | 81.00 +/- 32.91 (43-100) |
| Delete input 3, noise + damage | 3 | 73.33 +/- 46.19 (20-100) |
| Delete input 4, noise + damage | 3 | 58.33 +/- 39.27 (22-100) |
| Delete input 5, noise + damage | 3 | 52.67 +/- 33.02 (19-85) |
| Delete input 6, noise + damage | 3 | 60.33 +/- 39.02 (22-100) |
| Delete input 7, noise + damage | 3 | 44.67 +/- 47.96 (15-100) |

Because 9 of 15 condition summaries include censored episodes and N=3, these
measurements establish executable coverage and qualitative perturbation response
only. They do not validate the paper's numerical means or tolerances.

## Training attempt

Retraining was not represented as successful reproduction. The historical
dependency lock and seeds do not exist, and installing a modern TensorFlow/Gym
stack would create a new training environment rather than restore the original.
The curriculum target, pool sampling/commit behavior, damage rule, DQN interface,
and 50-through-59 schedule are nevertheless executable and regression-tested.

## Interpretation

The operator-level reference is accepted; the paper-level empirical claim is
only partially reproduced. Longer uncensored statistics require a separately
approved reconstruction protocol that either obtains the authors' historical
environment/seeds or labels every changed dependency and horizon as a new
replication study.
