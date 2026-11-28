# Joint action under upkeep and live disturbance

The [current architecture](../../docs/architecture/CLEF_COMBINER_CURRENT.svg) combines two recurrent visual histories at a shared actuator. The [frame timeline](../../docs/architecture/CLEF_COMBINER_TIMELINE.svg) shows the force queue and the recurrent timing. The previous [combining experiment](COMBINING.md) identified a reproducible three-second case under fixed gains and waived motor debit. This follow-up asks which protection matters and whether the functioning organization can handle controlled live disturbances. Human postural perturbation experiments motivate varying the direction and time of the disturbance. Clef's organizational test requires future evidence about the processes that restore the capacity to act. [Postural perturbations in multiple directions](https://pubmed.ncbi.nlm.nih.gov/3224674/) · [Closure of constraints](https://montevil.org/publications/articles/2015-mm-organisation-closure-constraints/)

## Protocol

Use the previously selected linear signs and clock schedule. Cross fixed gains with normal or waived motor debit. Fixing gains disables both gain changes and the associated renewal expenditure. Keep every other local rule, the sensor boundary, and the force conversion the same. Run standard starts for seed 131 and three comparison seeds. Repeat the four arms against identical recorded visual streams from the normal and protected live runs. Record the two potential contributions before any output mute, each motor-site reserve, the sum of renewal spent in each mesh, the combined force request, and actual applied force. The reference observations contain only the original timestamped visual landmarks.

On seed 131, fork any surviving live state at 750 ms and 1.5 s. Apply a sham intervention, a signed 0.12 m/s cart velocity change, or a signed 0.08 rad/s pole angular-velocity change. These are changes to the simulated environment. Controllers continue exchanging only landmarks and applied force. At the fork, preserve both outputs or mute one. Keep the copied actuator, pending command, reserves, and recurrent history. Assess the three-second horizon and recovery relative to the unperturbed both-output run of the same resource condition. Recovery is recorded only after leaving a band of 0.10 m and 0.025 rad relative to sham, then re-entering for 100 ms within 750 ms of the disturbance. A trial that remains inside the band throughout its available window is recorded separately from a departure followed by recovery.

## Results

The [saved records](joint_retention_results.json) contain 16 unperturbed live runs, 32 matched-input replays, and 90 live fork trials. Earlier ordinary and protected exit ticks reproduced on all four seeds. Same-controller replays reproduced every force and reserve sample. Sham both-output forks reproduced each original suffix exactly.

| Seed 131 condition | Unperturbed live outcome | First zero pole-path motor reserve on the normal visual stream |
| --- | --- | --- |
| Normal | Exit at 0.965 s | 0.675 s |
| Motor debit waived | Exit at 0.960 s | 0.690 s |
| Gains fixed, motor debit active | Reached 3 s | None during replay |
| Gains fixed, motor debit waived | Reached 3 s | None during replay |

The pole-path output faded along with its reserve in the normal and waived-debit arms. The cart path still produced a request at native exit. Holding gains fixed preserved reserve and restored the three-second result even with motor debit active. This localizes the observed dependence to gain evolution together with renewal expenditure. The test does not distinguish those two effects. No arm reached the horizon on the other three starts.

With gains fixed and both outputs active, every signed kick at 750 ms led to an exit in both resource arms. At 1.5 s, a positive pole kick recovered and reached three seconds in both arms. Re-entry was sustained by 635 ms after the kick with motor debit active and by 695 ms with it waived. In the active-debit arm, either output mute caused that particular kicked trial to exit. A different kick or resource regime could favor withholding the cart output. These outcomes show state-dependent disturbance tolerance under observer protection. They do not establish endogenous recovery of a damaged pathway.

The next comparison should separate the cost of renewal from the gain changes it produces on matched histories. The aim is to discover whether the original patch spends away a viable pole-path contribution, alters that pathway's function through changing gains, or does both. Keep the clocked seed-131 fork as a causal benchmark and test any repair mechanism on new worlds before calling it robust.

```powershell
python -m experiments.local_upkeep.joint_retention experiments/local_upkeep/joint_retention_results.json
python -m unittest experiments.local_upkeep.test_timing experiments.local_upkeep.test_patch experiments.organism_boundary.test_boundary experiments.streaming_body.test_body
```
