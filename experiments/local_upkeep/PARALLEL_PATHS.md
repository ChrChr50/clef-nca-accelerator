# Parallel sensory-history pathways

The [motor-link experiment](REACHABILITY.md) improved the cart contrast while degrading the pole-tip contrast. This comparison asks whether preserving the two histories until a common motor interface changes that tradeoff. Gollisch and Meister identified distinct retinal pathways whose timing converges at a downstream cell. Plasticine is an engineering precedent for keeping state local along parallel reconfigurable paths. The experiment borrows that structural separation. It uses the same recurrent rules in each path and adds no velocity feature, learned readout, or action policy. [Retinal convergence](https://pubmed.ncbi.nlm.nih.gov/18292344/) · [Plasticine](https://mast.stanford.edu/pubs/plasticine_a_reconfigurable_accelerator_for_parallel_patterns/)

## Protocol

- Compare the original mesh, the previous observer-selected motor-link setting, two duplicate meshes each receiving both landmarks, and two duplicate meshes each receiving one of the two landmarks. Each path has the same seeded signs, gains, clocks, primitive behaviors, and initial reserves. The duplicated mixed-input case controls for state count, actuation pooling, and the observer's merge choices. Identical mixed paths with both weights positive reproduce the original request, including during native live operation.
- The two paths form independent recurrent histories. Each produces a bounded local request. Their signed sum divided by two enters the same shared actuator, which advances once per frame. Observer-set merge coefficients are exhaustively tested at −1, 0, and +1 for each path. A zero coefficient withholds that request from the actuator while the path's primitive dynamics continue. Each path retains its own local resource ledger and accounts for the actual common force. The two-mesh arms use twice the recurrent state of the single mesh and double-account the motor debit in their two ledgers. The mixed and separate arms both incur these provisions.
- Select the merge coefficients on seeds 107–109 using the existing survival-based rule across both schedulers, separately for ordinary upkeep and the protected condition. Evaluate the original, the previous motor-link setting, and the selected coefficients on seeds 120–125. In replay, both the common-clock and arrival-driven variant receive the same visual streams. In live control, each affects its own world through the same actuator limits. Test first exit from the live balance envelope and the matched-pose replay contrast for each landmark. The reflex and an actuator-muted arm provide independent reference and passive-fall controls. The observer sets the weights at startup. The world supplies only visual landmarks while the simulations run.
- The structure under test intentionally assigns visual contacts to paths. It provides a controlled comparison of representational capacity and actuation. The eventual autonomous substrate must recruit and sustain those functions without the assignment supplied by this experiment.

```powershell
python -m experiments.local_upkeep.parallel_paths experiments/local_upkeep/parallel_results.json
python -m unittest experiments.local_upkeep.test_timing experiments.local_upkeep.test_patch experiments.organism_boundary.test_boundary experiments.streaming_body.test_body
```

## Results and decision

The [campaign records](parallel_results.json) include 216 development trials, 96 primary evaluation trials, 24 muted controls, six reflex references, and 384 paired replay contrasts. Under both resource regimes, selection kept one output active in each two-path arm. The mixed arm inverted the first output. The separate arm inverted the tip history's output and withheld the cart history's output. The separate arm therefore did not demonstrate successful combination of both histories.

| Setting | Median held-out balance, ordinary upkeep | Median held-out balance, fixed gains and motor debit waived | Three-second passes, protected |
| --- | ---: | ---: | ---: |
| Original | 0.605 s | 0.655 s | 0/12 |
| Previous motor-link setting | 1.230 s | 1.415 s | 0/12 |
| Duplicate mixed histories | 0.968 s | 1.318 s | 0/12 |
| Separate histories | 1.068 s | 1.753 s | 1/12 |

Each median pools six worlds and two schedulers. No ordinary-upkeep trial reached three seconds. The protected success was clocked seed 124. Muting the output on that matched world caused first exit after 1.075 s. The reflex reached the horizon on all six worlds. In the ordinary-upkeep evaluation, the separate arm used a median 42.6 site updates per simulated frame versus 18.5 for the previous single-mesh motor-link control while exiting sooner. This is a simulated-work comparison and requires energy measurement for any deployment claim.

The result establishes a limited capacity for action-dependent balance under observer-selected conditions. It leaves reliable joint use of the two visual histories and organizational self-maintenance open. Keep the separated pair and seed 124 as a reference for early failure and recovery assays. The next controlled comparison should test whether a local combining primitive can retain both contributions and improve live balance across worlds with meaningful cart drift as well as changes in pole motion. Establish this joint functional capacity before asking an endogenous mechanism to recruit and maintain it.
