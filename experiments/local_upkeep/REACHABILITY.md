# Reachability through alternate motor input pathways

The [pathway sensitivity experiment](PATHWAYS.md) found opposing contributions among the three signals arriving at layout 23's motor site. The reachability test asks how much that endpoint can accomplish with those same neighbors under an observer-selected local configuration. Reconfigurable engineering fabrics establish the distinction between what a substrate can express and how it is configured. Biological dynamic-clamp experiments illustrate why isolated coupling changes can be useful controls while circuit behavior remains a property of the ensemble. [Plasticine](https://mast.stanford.edu/pubs/plasticine_a_reconfigurable_accelerator_for_parallel_patterns/) · [Grashow, Brookings and Marder](https://pubmed.ncbi.nlm.nih.gov/20610748/)

## Protocol

At initialization, independently preserve, invert, or suppress signed drive on each of the three existing links into the motor site. Enumerate all 27 settings in the experiment harness. The substitution preserves initial gains, sensory and motor ports, the cost law, and all other local dynamics. Suppression sends zero signed drive and retains the ordinary activity field and local upkeep costs. The harness stores the setting as multiplier values on the existing signs. It does not implement a hardware switch or a runtime route selector.

Each configuration runs live on three development worlds under both the common clock and local arrivals. Ordinary upkeep is tested alongside fixed gains and waived motor debit. For each resource regime, choose a configuration using the three development worlds pooled across both schedulers. Rank first by three-second passes, then by worst-case duration, then by median duration. On exact ties prefer fewer interventions and finally use the fixed enumeration order. Evaluate the selected settings and the original on six held-out worlds, under both schedulers and regimes. Run the reflex independently as a live positive control.

On the held-out reflex streams, apply the matched-pose cart and pole-tip pulse at 275 and 450 ms. The same input histories go to each setting. Read the difference in requested force between the two polarities. Endpoints share a pose but differ in recent history. The reflex runs alongside each experiment as an observer reference. Selection uses live performance alone. No action labels, observer interventions, or hidden world variables enter the running patch after configuration. A positive live result would establish reachability under these observer-supplied settings. A negative result would bound this local search while leaving more distributed organizations open.

```powershell
python -m experiments.local_upkeep.reachability experiments/local_upkeep/reachability_results.json
python -m unittest experiments.local_upkeep.test_timing experiments.local_upkeep.test_patch experiments.organism_boundary.test_boundary experiments.streaming_body.test_body
```

## Results and decision

The [saved records](reachability_results.json) cover 324 development trials and 72 held-out trials in the patch, plus six held-out reflex runs. No patch trial balanced for three seconds. The best development time was 2.315 s with ordinary upkeep and 1.975 s with fixed gains and waived motor debit. All six held-out reflex runs reached the horizon.

| Setting on edges 3→7, 11→7, 6→7 | Held-out median with ordinary upkeep | Held-out median with fixed gains and motor debit waived |
| --- | ---: | ---: |
| Original | 0.948 s | 0.808 s |
| Suppress 3→7, preserve 11→7, invert 6→7 | 1.360 s | 1.553 s |
| Preserve 3→7 and 11→7, invert 6→7 | 1.053 s | 1.483 s |

Each median covers 12 runs across six held-out seeds and both schedules. The development winner under ordinary upkeep improved 8 of 12 paired held-out runs in that regime. Its maximum there was 2.215 s. On the held-out perturbations, its cart contrast agreed in sign with the reflex in 23/24 cases under ordinary upkeep, up from 0/24 for the original. Its pole-tip contrast agreed in 0/24, down from 12/24. The median cart contrast was +0.070 N, compared with +2.004 N for the reflex. The same local change therefore improved an aspect of directional control while worsening another.

The results bound the tested three-link settings for layout 23. Keep the best observed setting as a comparison. The next architecture comparison should intervene upstream of the scalar motor sum, testing whether the substrate can retain distinct temporal responses on independently reconfigurable paths before those paths combine. Keep the same two-stream interface and actuator. First require both useful combined responses and held-out live balance. Endogenous recruitment and reciprocal maintenance require a separate causal test on a viable organization.
