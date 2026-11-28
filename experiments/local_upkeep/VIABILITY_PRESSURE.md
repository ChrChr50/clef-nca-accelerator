# Ongoing visual displacement as viability pressure

The full target treats unsolved environmental conditions as ongoing disturbances to the active organization. A fallen edge or injected kick is a separate assay. In this experiment, visible displacement places continuing pressure on local resources while the cart and pole evolve normally. Di Paolo's account of adaptivity motivates testing regulation in relation to viability. The experiment supplies the initial visual reference and the local pressure law. It does not infer task meaning or establish organizational closure. [Autopoiesis, adaptivity, teleology, agency](https://ezequieldipaolo.net/wp-content/uploads/2011/10/autopoiesis_teleology_2005.pdf)

## Test design

All variants use the gain-limited patch, including ordinary link decay, renewal charges, and motor debit. Cross two local changes:

- **Exposure load.** A site spends up to 0.006 reserve per nominal 5 ms, proportional to the magnitude of its currently held direct sensory input. The calculation integrates the previous held sample over the elapsed interval. In the relevant upright range the magnitude of the observed tip offset grows with tilt in either direction. Sustaining an offset keeps charging even during identical frames. A zero input adds no exposure cost. The cart-pivot port follows the same rule.
- **Receiver demand.** Sites with reserve below 0.5 advertise a bounded deficit through the same local event calendar. Publications require a change of at least 0.02 and arrive after one hop. A sender divides its existing renewal allowance among outgoing links according to the last reported recipient deficits, with the original small uniform preference floor. The total budget law and motor interface stay in place. This is a recipient need signal, independent of whether supporting an individual path ultimately reduces the need.

Run constant visual input for 500 ms with five signed pole-tip offsets to verify graded pressure and sign symmetry independently of control. Then repeat seed 138 and evaluate six previously unused seeds across four starts and both schedules. Use only live balance to measure action performance. Count site wakes, activity messages and demand messages. These counters describe simulated work and communication. At equal task success and control deadlines, compare future whole-system latency and energy against CPU/GPU baselines on the same workloads. Transformer comparisons require tasks and interfaces that warrant that class of baseline. [NeuroBench framework](https://arxiv.org/abs/2304.04640)

## Results and direction

The [records](viability_pressure_results.json) contain 40 held-input tests, eight seed-138 reference runs, 192 new-start runs, and 24 live reflex controls. Both original reference runs reproduced their previous exit and work counts exactly.

Under the clocked load-only variant, pole sensory reserve after a held input was 0.764 upright, 0.389 for either signed 40-pixel offset, and 0.069 for either signed 100-pixel offset. The same ordering held under arrivals. That confirms the intended causal link from sustained visual displacement to reserve pressure, including while the sensory input stays constant.

| Arm | Three-second passes on new starts | Median time to first exit | Median total messages per frame |
| --- | ---: | ---: | ---: |
| Gain-limited reference | 0/48 | 0.595 s | 18.6 |
| Exposure load | 0/48 | 0.598 s | 18.6 |
| Receiver demand | 0/48 | 0.600 s | 22.8 |
| Load and demand | 0/48 | 0.600 s | 23.9 |

The reference and load-only arm retained all three seconds on seed 138 under both schedules. The combined arm fell at 2.430 s clocked and 2.490 s under arrivals. All 24 reflex controls passed. Demand-driven allocation increased total message work while providing no meaningful control improvement on the new-start panel. The patch exposes ongoing task strain internally. The tested allocation rule lacks a way to tell which pathways relieve that strain through their effects on the world.

For the next design comparison, test whether a local pathway contribution can gain eligibility when the receiving organization subsequently experiences strain relief. Use matched live and action-disconnected visual conditions to distinguish consequences of action from passive trajectories. Hold budgets and report both achieved task performance and full communication work. Endogenous production of the maintenance capacity and a measured hardware advantage remain distinct criteria.

```powershell
python -m experiments.local_upkeep.viability_pressure experiments/local_upkeep/viability_pressure_results.json
python -m unittest experiments.local_upkeep.test_timing experiments.local_upkeep.test_patch experiments.organism_boundary.test_boundary experiments.streaming_body.test_body
```
