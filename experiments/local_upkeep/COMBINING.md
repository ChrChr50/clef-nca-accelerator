# Local combination of cart and pole histories

The [parallel-path experiment](PARALLEL_PATHS.md) found one action-dependent balance episode under observer protection. Development selection muted the cart pathway. This experiment asks whether a bounded local merge can use both histories during more varied motion. Ohshiro, Angelaki and DeAngelis modeled multisensory interaction through divisive normalization. Their work motivates comparing activity-dependent gain sharing with a fixed sum. In Clef the magnitudes are signed pathway requests from two visual landmarks. The normalization heuristic supplies neither a sensory reliability estimate nor a CartPole-specific rule. [Multisensory normalization model](https://pubmed.ncbi.nlm.nih.gov/21552274/)

## Protocol

- The two recurrent meshes, shared actuator, feedback delays, and local upkeep laws are inherited from the prior comparison. The linear arm averages their signed requests. The normalized arm gives each path 25% of the merge gain and divides the remaining 50% in proportion to the magnitudes of the current requests. The weights sum to one, including the equal-weight fallback at zero, so the same output envelope applies. Each path always has a nonzero weight in the intact combined arms.
- The observer chooses two signs from the four combinations of −1 and +1 using development seeds 120, 123, and 124. Use the previously defined live ranking across both schedulers and every start type with ordinary upkeep. The chosen signs then stay fixed for all evaluation worlds, schedules, and resource regimes.
- Cross six held-out seeds with standard starts, a cart displacement and drift, a pole lean and angular motion, and both perturbations together with the opposing sign. The named perturbations change the simulated world's initial state only. The patch still receives only timestamped visible landmarks. Evaluate the previously selected one-mesh motor-link control, the protected tip-only configuration, and the independent reflex on the same starts.
- In matched sister runs, mute either cart or tip downstream of the merge weights. Both paths keep processing their input and affect the normalization weights as before. This tests the contribution of each path's direct request while keeping the weighting rule in place. If either mute helps, the intact merge has not demonstrated mutually useful direct contributions for that tested context. The result says nothing about how a future autonomous patch could assign these roles.

```powershell
python -m experiments.local_upkeep.combine experiments/local_upkeep/combining_results.json
python -m unittest experiments.local_upkeep.test_timing experiments.local_upkeep.test_patch experiments.organism_boundary.test_boundary experiments.streaming_body.test_body
```

## Results and decision

The [records](combining_results.json) contain 192 development trials, 384 intact evaluation trials, 384 matched ablations, and 24 reflex trials. Development selected two negative output signs for both merge laws. No ordinary-upkeep trial reached the three-second horizon. All 24 reflex trials reached it.

| Configuration | Held-out median under ordinary upkeep | Median with fixed gains and motor debit waived | Three-second passes, protected |
| --- | ---: | ---: | ---: |
| Previous single-mesh motor-link control | 0.695 s | 0.688 s | 0/48 |
| Tip-only output | 0.583 s | 0.625 s | 0/48 |
| Linear combination | 0.593 s | 0.618 s | 1/48 |
| Normalized combination | 0.610 s | 0.660 s | 0/48 |

The joint pass occurred on standard start seed 131, common clock, protected, with the linear merge. Muting the cart output moved first exit to 2.545 s. Muting the tip output moved it to 1.055 s. Both failures reproduced alongside the intact pass. Each output therefore contributed to sustaining the intact trajectory in this specific case. On the same seed's protected cart-drift start, the normalized configuration failed after 0.845 s and muting its cart output reached three seconds. Merely allocating positive gain to both paths is insufficient for context-appropriate use.

The more challenging combined starts remained far from sustained control. Across ordinary-upkeep runs their median exits were 0.325 s for the linear merge, 0.333 s for normalization, and 0.368 s for the single-mesh control. The two merge laws used median 36.67 and 37.09 site updates per simulated frame across ordinary-upkeep trials, versus 17.95 for the single mesh. This implementation supplies the pathway roles and merge signs externally and provides no evidence for hardware energy savings.

Retain seed 131 as a joint action benchmark. Before introducing another combining law, compare the successful protected run and its ordinary-upkeep counterpart on matched visual histories. Cross gain freezing and motor debit separately, then apply a modest live disturbance after the joint response is already established. Locate the first loss of a useful contribution from either path. That establishes a concrete functional dependency to maintain before testing whether the substrate can recruit and sustain replacement paths endogenously.
